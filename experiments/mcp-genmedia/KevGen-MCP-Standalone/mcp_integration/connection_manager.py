"""
MCP Connection Manager

This module manages connections to MCP servers, handles connection pooling,
lifecycle management, and provides a high-level interface for executing
MCP operations across multiple servers.
"""

import asyncio
import json
import os
import signal
import time
from typing import Dict, List, Optional, Any, Callable, Union
from dataclasses import dataclass, field
from contextlib import asynccontextmanager
from loguru import logger

from ..adk_agent.config import MCPServerConfig, ADKAgentConfig
from .server_discovery import MCPServerDiscovery, MCPServerStatus
from .error_handlers import (
    MCPError,
    MCPConnectionError,
    MCPTimeoutError,
    MCPServerError,
    MCPErrorHandler,
    MCPCircuitBreaker,
    with_error_handling
)


@dataclass
class MCPConnection:
    """Represents an active connection to an MCP server."""
    
    server_name: str
    server_config: MCPServerConfig
    process: Optional[asyncio.subprocess.Process] = None
    connected: bool = False
    connection_time: Optional[float] = None
    last_activity: Optional[float] = None
    request_counter: int = 0
    active_requests: Dict[int, asyncio.Future] = field(default_factory=dict)
    _lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    _reader_task: Optional[asyncio.Task] = None
    _initialized: bool = False


class MCPConnectionPool:
    """
    Pool of connections to MCP servers with automatic lifecycle management.
    """
    
    def __init__(self, max_connections: int = 10):
        self.max_connections = max_connections
        self.connections: Dict[str, MCPConnection] = {}
        self.connection_lock = asyncio.Lock()
    
    async def get_connection(self, server_name: str, server_config: MCPServerConfig) -> MCPConnection:
        """Get or create a connection to an MCP server."""
        async with self.connection_lock:
            if server_name in self.connections:
                connection = self.connections[server_name]
                if connection.connected and connection.process and connection.process.returncode is None:
                    return connection
                else:
                    # Clean up stale connection
                    await self._cleanup_connection(server_name)
            
            # Create new connection
            connection = await self._create_connection(server_name, server_config)
            self.connections[server_name] = connection
            return connection
    
    async def _create_connection(self, server_name: str, server_config: MCPServerConfig) -> MCPConnection:
        """Create a new connection to an MCP server."""
        connection = MCPConnection(
            server_name=server_name,
            server_config=server_config
        )
        
        try:
            # Start the MCP server process
            env = {**os.environ, **server_config.env} if server_config.env else None
            
            connection.process = await asyncio.create_subprocess_exec(
                server_config.command,
                *server_config.args,
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env=env
            )
            
            connection.connection_time = time.time()
            connection.connected = True
            
            # Start response reader task
            connection._reader_task = asyncio.create_task(
                self._response_reader(connection),
                name=f"reader_{server_name}"
            )
            
            # Initialize the connection
            await self._initialize_connection(connection)
            
            logger.info(f"Created new connection to {server_name}")
            return connection
            
        except Exception as e:
            await self._cleanup_connection(server_name, connection)
            raise MCPConnectionError(f"Failed to create connection to {server_name}: {e}", server_name)
    
    async def _initialize_connection(self, connection: MCPConnection) -> None:
        """Initialize an MCP connection with the initialize request."""
        init_request = {
            "jsonrpc": "2.0",
            "id": 0,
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
        
        try:
            response = await self._send_request(connection, init_request, timeout=30.0)
            
            if "error" in response:
                raise MCPServerError(
                    f"Server initialization failed: {response['error']}",
                    connection.server_name,
                    error_code=response['error'].get('code')
                )
            
            connection._initialized = True
            logger.debug(f"Initialized connection to {connection.server_name}")
            
        except Exception as e:
            raise MCPConnectionError(
                f"Failed to initialize connection to {connection.server_name}: {e}",
                connection.server_name
            )
    
    async def _response_reader(self, connection: MCPConnection) -> None:
        """Background task to read responses from an MCP server."""
        try:
            while connection.connected and connection.process:
                if connection.process.stdout.at_eof():
                    break
                
                line = await connection.process.stdout.readline()
                if not line:
                    break
                
                try:
                    response = json.loads(line.decode().strip())
                    await self._handle_response(connection, response)
                except json.JSONDecodeError as e:
                    logger.warning(f"Invalid JSON from {connection.server_name}: {e}")
                except Exception as e:
                    logger.error(f"Error processing response from {connection.server_name}: {e}")
        
        except Exception as e:
            logger.error(f"Response reader failed for {connection.server_name}: {e}")
        
        finally:
            # Mark connection as disconnected
            connection.connected = False
    
    async def _handle_response(self, connection: MCPConnection, response: Dict[str, Any]) -> None:
        """Handle a response from an MCP server."""
        request_id = response.get("id")
        
        if request_id is not None and request_id in connection.active_requests:
            future = connection.active_requests.pop(request_id)
            if not future.done():
                future.set_result(response)
        else:
            # Handle notifications or unexpected responses
            logger.debug(f"Received notification from {connection.server_name}: {response}")
    
    async def _send_request(self, connection: MCPConnection, request: Dict[str, Any], 
                           timeout: Optional[float] = None) -> Dict[str, Any]:
        """Send a request to an MCP server and wait for response."""
        if not connection.connected or not connection.process:
            raise MCPConnectionError(f"Connection to {connection.server_name} is not available")
        
        if not connection._initialized and request.get("method") != "initialize":
            raise MCPConnectionError(f"Connection to {connection.server_name} is not initialized")
        
        async with connection._lock:
            # Assign request ID
            connection.request_counter += 1
            request["id"] = connection.request_counter
            
            # Create future for response
            response_future = asyncio.Future()
            connection.active_requests[request["id"]] = response_future
            
            try:
                # Send request
                request_json = json.dumps(request) + "\n"
                connection.process.stdin.write(request_json.encode())
                await connection.process.stdin.drain()
                
                connection.last_activity = time.time()
                
                # Wait for response
                timeout = timeout or connection.server_config.timeout
                response = await asyncio.wait_for(response_future, timeout=timeout)
                
                return response
                
            except asyncio.TimeoutError:
                # Clean up the pending request
                connection.active_requests.pop(request["id"], None)
                raise MCPTimeoutError(
                    f"Request timeout after {timeout}s",
                    connection.server_name,
                    {"method": request.get("method"), "timeout": timeout}
                )
            except Exception as e:
                # Clean up the pending request
                connection.active_requests.pop(request["id"], None)
                raise MCPConnectionError(
                    f"Failed to send request: {e}",
                    connection.server_name,
                    {"method": request.get("method")}
                )
    
    async def send_request(self, server_name: str, server_config: MCPServerConfig,
                          request: Dict[str, Any], timeout: Optional[float] = None) -> Dict[str, Any]:
        """Send a request to an MCP server through the connection pool."""
        connection = await self.get_connection(server_name, server_config)
        return await self._send_request(connection, request, timeout)
    
    async def _cleanup_connection(self, server_name: str, connection: Optional[MCPConnection] = None) -> None:
        """Clean up a connection and its resources."""
        if connection is None:
            connection = self.connections.get(server_name)
        
        if connection:
            connection.connected = False
            
            # Cancel reader task
            if connection._reader_task and not connection._reader_task.done():
                connection._reader_task.cancel()
                try:
                    await connection._reader_task
                except asyncio.CancelledError:
                    pass
            
            # Terminate process
            if connection.process:
                try:
                    connection.process.terminate()
                    await asyncio.wait_for(connection.process.wait(), timeout=5.0)
                except asyncio.TimeoutError:
                    connection.process.kill()
                    await connection.process.wait()
                except Exception as e:
                    logger.warning(f"Error terminating process for {server_name}: {e}")
            
            # Resolve any pending requests with errors
            for request_id, future in connection.active_requests.items():
                if not future.done():
                    future.set_exception(
                        MCPConnectionError(f"Connection to {server_name} closed", server_name)
                    )
            connection.active_requests.clear()
        
        # Remove from pool
        if server_name in self.connections:
            del self.connections[server_name]
        
        logger.debug(f"Cleaned up connection to {server_name}")
    
    async def close_all_connections(self) -> None:
        """Close all connections in the pool."""
        for server_name in list(self.connections.keys()):
            await self._cleanup_connection(server_name)
        
        logger.info("Closed all connections in pool")
    
    def get_active_connections(self) -> List[str]:
        """Get list of active connection names."""
        return [
            name for name, conn in self.connections.items()
            if conn.connected and conn.process and conn.process.returncode is None
        ]


class MCPConnectionManager:
    """
    High-level manager for MCP server connections and operations.
    
    Provides an interface for executing operations across multiple MCP servers
    with automatic failover, load balancing, and error handling.
    """
    
    def __init__(self, config: ADKAgentConfig, discovery: MCPServerDiscovery, 
                 error_handler: MCPErrorHandler):
        self.config = config
        self.discovery = discovery
        self.error_handler = error_handler
        
        # Connection pool
        self.connection_pool = MCPConnectionPool(
            max_connections=config.global_server_settings.max_concurrent_connections
        )
        
        # Circuit breaker for servers
        self.circuit_breaker = MCPCircuitBreaker(
            failure_threshold=5,
            recovery_timeout=60
        )
        
        # Operation statistics
        self.operation_stats: Dict[str, Dict[str, Any]] = {}
        
        # Shutdown flag
        self._shutdown = False
    
    async def execute_tool_call(self, tool_name: str, arguments: Dict[str, Any],
                               preferred_server: Optional[str] = None,
                               capability_filter: Optional[str] = None) -> Dict[str, Any]:
        """
        Execute a tool call on an appropriate MCP server.
        
        Args:
            tool_name: Name of the tool to call
            arguments: Tool arguments
            preferred_server: Preferred server name (optional)
            capability_filter: Required capability (optional)
            
        Returns:
            Tool execution result
        """
        # Get suitable servers
        servers = await self._get_suitable_servers(tool_name, preferred_server, capability_filter)
        
        if not servers:
            raise MCPError(
                f"No suitable servers found for tool '{tool_name}'",
                details={"tool": tool_name, "capability": capability_filter}
            )
        
        # Try servers in order until one succeeds
        last_error = None
        for server_status in servers:
            server_name = server_status.name
            
            # Check circuit breaker
            if not self.circuit_breaker.can_execute(server_name):
                logger.debug(f"Circuit breaker open for {server_name}, skipping")
                continue
            
            try:
                result = await self._execute_tool_on_server(
                    server_name, tool_name, arguments
                )
                
                # Record success
                self.circuit_breaker.record_success(server_name)
                self._record_operation_success(server_name, tool_name)
                
                return result
                
            except Exception as e:
                last_error = e
                self.circuit_breaker.record_failure(server_name)
                self._record_operation_failure(server_name, tool_name, str(e))
                
                logger.warning(f"Tool call failed on {server_name}: {e}")
                continue
        
        # All servers failed
        raise MCPError(
            f"Tool '{tool_name}' failed on all suitable servers",
            details={
                "tool": tool_name,
                "last_error": str(last_error) if last_error else None,
                "servers_tried": [s.name for s in servers]
            }
        )
    
    async def _get_suitable_servers(self, tool_name: str, preferred_server: Optional[str] = None,
                                   capability_filter: Optional[str] = None) -> List[MCPServerStatus]:
        """Get servers suitable for executing a specific tool."""
        available_servers = self.discovery.get_available_servers()
        
        if not available_servers:
            return []
        
        suitable_servers = []
        
        # Filter by capability if specified
        if capability_filter:
            for status in available_servers.values():
                if status.capabilities and capability_filter in status.capabilities:
                    suitable_servers.append(status)
        else:
            # Check which servers have the requested tool
            for status in available_servers.values():
                if status.tools:
                    for tool in status.tools:
                        if tool.get("name") == tool_name:
                            suitable_servers.append(status)
                            break
        
        if not suitable_servers:
            # Fallback: use all available servers
            suitable_servers = list(available_servers.values())
        
        # Prioritize preferred server if specified and available
        if preferred_server:
            preferred_status = None
            other_servers = []
            
            for status in suitable_servers:
                if status.name == preferred_server:
                    preferred_status = status
                else:
                    other_servers.append(status)
            
            if preferred_status:
                suitable_servers = [preferred_status] + other_servers
        
        # Sort by response time (fastest first)
        suitable_servers.sort(key=lambda s: s.response_time or float('inf'))
        
        return suitable_servers
    
    async def _execute_tool_on_server(self, server_name: str, tool_name: str,
                                     arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a tool call on a specific server."""
        server_config = self.config.servers.get(server_name)
        if not server_config:
            raise MCPError(f"Server {server_name} not found in configuration")
        
        request = {
            "jsonrpc": "2.0",
            "method": "tools/call",
            "params": {
                "name": tool_name,
                "arguments": arguments
            }
        }
        
        response = await with_error_handling(
            "tool_call",
            server_name,
            self.error_handler,
            self.connection_pool.send_request,
            server_name,
            server_config,
            request
        )
        
        if "error" in response:
            raise MCPServerError(
                f"Tool call error: {response['error']}",
                server_name,
                error_code=response['error'].get('code')
            )
        
        return response.get("result", {})
    
    async def list_tools(self, server_name: Optional[str] = None) -> Dict[str, List[Dict[str, Any]]]:
        """
        List available tools from one or all servers.
        
        Args:
            server_name: Specific server name, or None for all servers
            
        Returns:
            Dictionary mapping server names to their tool lists
        """
        result = {}
        available_servers = self.discovery.get_available_servers()
        
        servers_to_query = []
        if server_name:
            if server_name in available_servers:
                servers_to_query = [server_name]
        else:
            servers_to_query = list(available_servers.keys())
        
        for srv_name in servers_to_query:
            try:
                server_config = self.config.servers.get(srv_name)
                if not server_config:
                    continue
                
                request = {
                    "jsonrpc": "2.0",
                    "method": "tools/list",
                    "params": {}
                }
                
                response = await self.connection_pool.send_request(
                    srv_name, server_config, request
                )
                
                if "result" in response:
                    result[srv_name] = response["result"].get("tools", [])
                else:
                    result[srv_name] = []
                
            except Exception as e:
                logger.warning(f"Failed to list tools from {srv_name}: {e}")
                result[srv_name] = []
        
        return result
    
    def _record_operation_success(self, server_name: str, operation: str) -> None:
        """Record successful operation statistics."""
        if server_name not in self.operation_stats:
            self.operation_stats[server_name] = {"success": 0, "failure": 0, "operations": {}}
        
        stats = self.operation_stats[server_name]
        stats["success"] += 1
        
        if operation not in stats["operations"]:
            stats["operations"][operation] = {"success": 0, "failure": 0}
        stats["operations"][operation]["success"] += 1
    
    def _record_operation_failure(self, server_name: str, operation: str, error: str) -> None:
        """Record failed operation statistics."""
        if server_name not in self.operation_stats:
            self.operation_stats[server_name] = {"success": 0, "failure": 0, "operations": {}}
        
        stats = self.operation_stats[server_name]
        stats["failure"] += 1
        
        if operation not in stats["operations"]:
            stats["operations"][operation] = {"success": 0, "failure": 0}
        stats["operations"][operation]["failure"] += 1
    
    def get_connection_status(self) -> Dict[str, Any]:
        """Get status of all connections."""
        active_connections = self.connection_pool.get_active_connections()
        available_servers = self.discovery.get_available_servers()
        
        return {
            "active_connections": len(active_connections),
            "available_servers": len(available_servers),
            "connections": active_connections,
            "servers": list(available_servers.keys()),
            "circuit_breaker_states": {
                name: self.circuit_breaker.get_server_state(name)
                for name in available_servers.keys()
            },
            "operation_stats": self.operation_stats
        }
    
    @asynccontextmanager
    async def managed_connection(self, server_name: str):
        """Context manager for managed connections."""
        server_config = self.config.servers.get(server_name)
        if not server_config:
            raise MCPError(f"Server {server_name} not found in configuration")
        
        connection = await self.connection_pool.get_connection(server_name, server_config)
        try:
            yield connection
        finally:
            # Connection cleanup is handled by the pool
            pass
    
    async def shutdown(self) -> None:
        """Shutdown the connection manager and clean up resources."""
        self._shutdown = True
        await self.connection_pool.close_all_connections()
        logger.info("MCP Connection Manager shutdown complete")