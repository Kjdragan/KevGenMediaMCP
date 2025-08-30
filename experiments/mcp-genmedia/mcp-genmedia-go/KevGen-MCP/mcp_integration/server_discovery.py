"""
MCP Server Discovery

This module provides dynamic discovery and availability checking for MCP servers
based on the configuration. It handles server health checks, capability detection,
and maintains the list of available servers.
"""

import asyncio
import subprocess
import shutil
import json
import os
from typing import Dict, List, Optional, Set, Tuple, Any
from dataclasses import dataclass
from pathlib import Path
from loguru import logger

from ..adk_agent.config import MCPServerConfig, ADKAgentConfig
from .error_handlers import (
    MCPError, 
    MCPConnectionError, 
    MCPTimeoutError, 
    MCPErrorHandler,
    with_error_handling
)


@dataclass
class MCPServerStatus:
    """Status information for an MCP server."""
    
    name: str
    available: bool
    version: Optional[str] = None
    capabilities: List[str] = None
    tools: List[Dict[str, Any]] = None
    last_check: Optional[float] = None
    error_message: Optional[str] = None
    response_time: Optional[float] = None


class MCPServerDiscovery:
    """
    Handles discovery and health checking of MCP servers.
    
    This class is responsible for:
    - Discovering which configured MCP servers are actually available
    - Performing health checks on servers
    - Caching server status and capabilities
    - Providing fallback server selection
    """
    
    def __init__(self, config: ADKAgentConfig, error_handler: MCPErrorHandler):
        self.config = config
        self.error_handler = error_handler
        
        # Server status cache
        self.server_status: Dict[str, MCPServerStatus] = {}
        
        # Discovery lock to prevent concurrent discovery operations
        self._discovery_lock = asyncio.Lock()
        
        # Health check task
        self._health_check_task: Optional[asyncio.Task] = None
        self._shutdown_event = asyncio.Event()
    
    async def discover_available_servers(self, force_refresh: bool = False) -> Dict[str, MCPServerStatus]:
        """
        Discover which configured MCP servers are available.
        
        Args:
            force_refresh: If True, ignore cached results and rediscover all servers
            
        Returns:
            Dictionary of available servers and their status
        """
        async with self._discovery_lock:
            logger.info("Starting MCP server discovery...")
            
            enabled_servers = self.config.get_enabled_servers()
            
            if not enabled_servers:
                logger.warning("No enabled MCP servers found in configuration")
                return {}
            
            # Create discovery tasks for all enabled servers
            discovery_tasks = []
            for server_name, server_config in enabled_servers.items():
                if force_refresh or server_name not in self.server_status:
                    task = asyncio.create_task(
                        self._discover_server(server_name, server_config),
                        name=f"discover_{server_name}"
                    )
                    discovery_tasks.append(task)
                else:
                    # Use cached status but still perform a quick health check
                    task = asyncio.create_task(
                        self._quick_health_check(server_name, server_config),
                        name=f"health_{server_name}"
                    )
                    discovery_tasks.append(task)
            
            # Wait for all discovery tasks to complete
            if discovery_tasks:
                results = await asyncio.gather(*discovery_tasks, return_exceptions=True)
                
                for i, result in enumerate(results):
                    if isinstance(result, Exception):
                        task_name = discovery_tasks[i].get_name()
                        logger.error(f"Discovery task {task_name} failed: {result}")
            
            # Filter and return available servers
            available_servers = {
                name: status for name, status in self.server_status.items()
                if status.available
            }
            
            logger.info(
                f"Discovery complete: {len(available_servers)}/{len(enabled_servers)} servers available"
            )
            
            return available_servers
    
    async def _discover_server(self, server_name: str, server_config: MCPServerConfig) -> None:
        """Discover a single MCP server and check its capabilities."""
        start_time = asyncio.get_event_loop().time()
        
        logger.debug(f"Discovering server: {server_name}")
        
        try:
            # Check if the server command exists
            if not await self._check_command_exists(server_config.command):
                raise MCPConnectionError(
                    f"Command '{server_config.command}' not found",
                    server_name,
                    {"command": server_config.command}
                )
            
            # Perform health check and get capabilities
            server_info = await with_error_handling(
                "discovery",
                server_name,
                self.error_handler,
                self._perform_server_health_check,
                server_config
            )
            
            response_time = asyncio.get_event_loop().time() - start_time
            
            # Update server status
            self.server_status[server_name] = MCPServerStatus(
                name=server_name,
                available=True,
                version=server_info.get("version"),
                capabilities=server_info.get("capabilities", server_config.capabilities),
                tools=server_info.get("tools", []),
                last_check=asyncio.get_event_loop().time(),
                response_time=response_time
            )
            
            logger.info(
                f"Server {server_name} discovered successfully "
                f"(response time: {response_time:.2f}s, tools: {len(server_info.get('tools', []))})"
            )
            
        except Exception as e:
            logger.warning(f"Server {server_name} discovery failed: {e}")
            
            self.server_status[server_name] = MCPServerStatus(
                name=server_name,
                available=False,
                last_check=asyncio.get_event_loop().time(),
                error_message=str(e)
            )
    
    async def _quick_health_check(self, server_name: str, server_config: MCPServerConfig) -> None:
        """Perform a quick health check on a previously discovered server."""
        if server_name not in self.server_status:
            await self._discover_server(server_name, server_config)
            return
        
        start_time = asyncio.get_event_loop().time()
        
        try:
            # Simple command existence check for quick health check
            if not await self._check_command_exists(server_config.command):
                raise MCPConnectionError(f"Command '{server_config.command}' not found", server_name)
            
            response_time = asyncio.get_event_loop().time() - start_time
            
            # Update status
            status = self.server_status[server_name]
            status.available = True
            status.last_check = asyncio.get_event_loop().time()
            status.response_time = response_time
            status.error_message = None
            
            logger.debug(f"Server {server_name} health check passed ({response_time:.2f}s)")
            
        except Exception as e:
            logger.warning(f"Server {server_name} health check failed: {e}")
            
            status = self.server_status[server_name]
            status.available = False
            status.last_check = asyncio.get_event_loop().time()
            status.error_message = str(e)
    
    async def _check_command_exists(self, command: str) -> bool:
        """Check if a command exists in the system PATH."""
        try:
            # Use 'which' command to check if the binary exists
            result = await asyncio.create_subprocess_exec(
                "which", command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            await asyncio.wait_for(result.wait(), timeout=5.0)
            return result.returncode == 0
            
        except (asyncio.TimeoutError, FileNotFoundError):
            # Fallback to shutil.which for broader compatibility
            return shutil.which(command) is not None
    
    async def _perform_server_health_check(self, server_config: MCPServerConfig) -> Dict[str, Any]:
        """
        Perform a comprehensive health check on an MCP server.
        
        Returns server information including version, capabilities, and available tools.
        """
        if server_config.transport == "stdio":
            return await self._stdio_health_check(server_config)
        else:
            raise MCPConnectionError(
                f"Unsupported transport: {server_config.transport}",
                server_config.name
            )
    
    async def _stdio_health_check(self, server_config: MCPServerConfig) -> Dict[str, Any]:
        """Perform health check using stdio transport."""
        try:
            # Create subprocess
            process = await asyncio.create_subprocess_exec(
                server_config.command,
                *server_config.args,
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env={**os.environ, **server_config.env} if server_config.env else None
            )
            
            # Send initialization request
            init_request = {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {
                        "roots": {
                            "listChanged": True
                        },
                        "sampling": {}
                    },
                    "clientInfo": {
                        "name": "KevGen-MCP-Agent",
                        "version": "1.0.0"
                    }
                }
            }
            
            request_json = json.dumps(init_request) + "\n"
            
            # Send request with timeout
            process.stdin.write(request_json.encode())
            await process.stdin.drain()
            
            # Read response with timeout
            response_line = await asyncio.wait_for(
                process.stdout.readline(),
                timeout=server_config.timeout
            )
            
            if not response_line:
                raise MCPTimeoutError("No response from server", server_config.name)
            
            response = json.loads(response_line.decode().strip())
            
            if "error" in response:
                raise MCPServerError(
                    f"Server initialization failed: {response['error']}",
                    server_config.name,
                    error_code=response['error'].get('code')
                )
            
            server_info = response.get("result", {})
            
            # Get tools list
            tools_request = {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/list",
                "params": {}
            }
            
            tools_json = json.dumps(tools_request) + "\n"
            process.stdin.write(tools_json.encode())
            await process.stdin.drain()
            
            tools_response_line = await asyncio.wait_for(
                process.stdout.readline(),
                timeout=10.0
            )
            
            tools_response = json.loads(tools_response_line.decode().strip())
            tools = tools_response.get("result", {}).get("tools", [])
            
            # Clean up process
            process.terminate()
            await process.wait()
            
            return {
                "version": server_info.get("serverInfo", {}).get("version"),
                "capabilities": server_config.capabilities,
                "tools": tools,
                "server_info": server_info
            }
            
        except asyncio.TimeoutError:
            if 'process' in locals():
                process.terminate()
                await process.wait()
            raise MCPTimeoutError(f"Health check timeout after {server_config.timeout}s", server_config.name)
        
        except json.JSONDecodeError as e:
            raise MCPServerError(f"Invalid JSON response: {e}", server_config.name)
        
        except Exception as e:
            if 'process' in locals():
                try:
                    process.terminate()
                    await process.wait()
                except:
                    pass
            raise MCPConnectionError(f"Health check failed: {e}", server_config.name)
    
    def get_available_servers(self) -> Dict[str, MCPServerStatus]:
        """Get currently available servers."""
        return {
            name: status for name, status in self.server_status.items()
            if status.available
        }
    
    def get_servers_by_capability(self, capability: str) -> List[MCPServerStatus]:
        """Get available servers that support a specific capability."""
        available_servers = self.get_available_servers()
        
        matching_servers = []
        for status in available_servers.values():
            if status.capabilities and capability in status.capabilities:
                matching_servers.append(status)
        
        # Sort by response time (fastest first)
        matching_servers.sort(key=lambda s: s.response_time or float('inf'))
        
        return matching_servers
    
    def get_best_server_for_capability(self, capability: str) -> Optional[MCPServerStatus]:
        """Get the best available server for a specific capability."""
        servers = self.get_servers_by_capability(capability)
        return servers[0] if servers else None
    
    def get_fallback_servers(self, primary_server: str, capability: str) -> List[MCPServerStatus]:
        """Get fallback servers for a capability, excluding the primary server."""
        servers = self.get_servers_by_capability(capability)
        return [s for s in servers if s.name != primary_server]
    
    def start_health_monitoring(self) -> None:
        """Start continuous health monitoring of discovered servers."""
        if self._health_check_task and not self._health_check_task.done():
            logger.warning("Health monitoring is already running")
            return
        
        self._shutdown_event.clear()
        self._health_check_task = asyncio.create_task(self._health_monitor_loop())
        logger.info(f"Started health monitoring (interval: {self.config.mcp_health_check_interval}s)")
    
    async def stop_health_monitoring(self) -> None:
        """Stop continuous health monitoring."""
        if self._health_check_task and not self._health_check_task.done():
            self._shutdown_event.set()
            await self._health_check_task
            logger.info("Stopped health monitoring")
    
    async def _health_monitor_loop(self) -> None:
        """Continuous health monitoring loop."""
        while not self._shutdown_event.is_set():
            try:
                # Wait for health check interval or shutdown signal
                await asyncio.wait_for(
                    self._shutdown_event.wait(),
                    timeout=self.config.mcp_health_check_interval
                )
                # If we reach here, shutdown was signaled
                break
                
            except asyncio.TimeoutError:
                # Time for health check
                if self.server_status:
                    await self._perform_health_checks()
    
    async def _perform_health_checks(self) -> None:
        """Perform health checks on all discovered servers."""
        enabled_servers = self.config.get_enabled_servers()
        
        health_tasks = []
        for server_name in self.server_status.keys():
            if server_name in enabled_servers:
                task = asyncio.create_task(
                    self._quick_health_check(server_name, enabled_servers[server_name]),
                    name=f"health_{server_name}"
                )
                health_tasks.append(task)
        
        if health_tasks:
            await asyncio.gather(*health_tasks, return_exceptions=True)
    
    def get_discovery_summary(self) -> Dict[str, Any]:
        """Get a summary of the discovery process and current server status."""
        total_configured = len(self.config.get_enabled_servers())
        available_count = len(self.get_available_servers())
        
        server_summary = {}
        for name, status in self.server_status.items():
            server_summary[name] = {
                "available": status.available,
                "response_time": status.response_time,
                "tools_count": len(status.tools) if status.tools else 0,
                "capabilities": status.capabilities or [],
                "last_check": status.last_check,
                "error": status.error_message
            }
        
        return {
            "total_configured": total_configured,
            "available": available_count,
            "unavailable": total_configured - available_count,
            "servers": server_summary,
            "discovery_ratio": available_count / total_configured if total_configured > 0 else 0
        }