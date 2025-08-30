"""
KevGen-MCP ADK Agent

This module contains the main ADK agent implementation that integrates Google ADK
with MCP (Model Context Protocol) servers to provide a comprehensive creative
multimedia assistant capability.
"""

import asyncio
import sys
from typing import Dict, Any, List, Optional, Union, Callable
from pathlib import Path
import traceback
from loguru import logger

# Google ADK imports
try:
    from google_adk import Agent, AgentRegistry, tools as adk_tools
    from google_adk.toolsets import MCPToolset
    from google_adk.core import Tool, ToolResponse, ToolError
except ImportError as e:
    logger.error(f"Failed to import Google ADK: {e}")
    logger.error("Please ensure google-adk is installed: pip install google-adk[all]")
    sys.exit(1)

from .config import ADKAgentConfig
from ..mcp_integration import (
    MCPServerDiscovery,
    MCPConnectionManager,
    MCPErrorHandler,
    MCPError,
    MCPConnectionError,
    MCPServerError,
    MCPTimeoutError
)


class KevGenMCPToolset(MCPToolset):
    """
    Custom MCP toolset that integrates with the KevGen-MCP infrastructure.
    
    Extends the base MCPToolset to work with our connection manager,
    server discovery, and error handling systems.
    """
    
    def __init__(self, connection_manager: MCPConnectionManager, 
                 discovery: MCPServerDiscovery, config: ADKAgentConfig):
        self.connection_manager = connection_manager
        self.discovery = discovery
        self.config = config
        self._tools_cache: Optional[Dict[str, List[Dict[str, Any]]]] = None
        
        # Initialize with empty server list - will be populated by discovery
        super().__init__(servers=[])
    
    async def initialize(self) -> None:
        """Initialize the toolset by discovering available MCP servers."""
        logger.info("Initializing KevGen MCP Toolset...")
        
        # Discover available servers
        available_servers = await self.discovery.discover_available_servers()
        
        if not available_servers:
            logger.warning("No MCP servers available during initialization")
            return
        
        # Load tools from all available servers
        await self._refresh_tools()
        
        logger.info(f"KevGen MCP Toolset initialized with {len(available_servers)} servers")
    
    async def _refresh_tools(self) -> None:
        """Refresh the tools cache from all available servers."""
        try:
            self._tools_cache = await self.connection_manager.list_tools()
            
            # Convert to ADK Tool format and register
            self._tools = []
            for server_name, tools in self._tools_cache.items():
                for tool_info in tools:
                    adk_tool = self._convert_mcp_tool_to_adk(tool_info, server_name)
                    if adk_tool:
                        self._tools.append(adk_tool)
            
            logger.info(f"Loaded {len(self._tools)} tools from MCP servers")
            
        except Exception as e:
            logger.error(f"Failed to refresh tools: {e}")
            self._tools_cache = {}
            self._tools = []
    
    def _convert_mcp_tool_to_adk(self, tool_info: Dict[str, Any], server_name: str) -> Optional[Tool]:
        """Convert an MCP tool definition to an ADK Tool."""
        try:
            tool_name = tool_info.get("name")
            if not tool_name:
                return None
            
            # Create a unique tool name that includes the server
            unique_name = f"{server_name}_{tool_name}"
            
            # Extract tool metadata
            description = tool_info.get("description", f"{tool_name} from {server_name}")
            input_schema = tool_info.get("inputSchema", {})
            
            # Create the tool execution function
            async def tool_executor(**kwargs) -> ToolResponse:
                try:
                    result = await self.connection_manager.execute_tool_call(
                        tool_name, kwargs, preferred_server=server_name
                    )
                    
                    return ToolResponse(
                        content=result.get("content", []),
                        metadata={"server": server_name, "tool": tool_name}
                    )
                    
                except MCPError as e:
                    return ToolError(
                        message=str(e),
                        details={"server": server_name, "tool": tool_name, "error": str(e)}
                    )
                except Exception as e:
                    logger.error(f"Unexpected error in tool {unique_name}: {e}")
                    return ToolError(
                        message=f"Internal error: {str(e)}",
                        details={"server": server_name, "tool": tool_name}
                    )
            
            # Create ADK Tool
            return Tool(
                name=unique_name,
                description=description,
                parameters=input_schema.get("properties", {}),
                required=input_schema.get("required", []),
                function=tool_executor
            )
            
        except Exception as e:
            logger.warning(f"Failed to convert tool {tool_info.get('name', 'unknown')}: {e}")
            return None
    
    async def get_tools(self) -> List[Tool]:
        """Get all available tools from MCP servers."""
        if self._tools_cache is None:
            await self._refresh_tools()
        
        return self._tools or []
    
    async def health_check(self) -> Dict[str, Any]:
        """Perform health check on all MCP servers."""
        available_servers = self.discovery.get_available_servers()
        connection_status = self.connection_manager.get_connection_status()
        discovery_summary = self.discovery.get_discovery_summary()
        
        return {
            "status": "healthy" if available_servers else "unhealthy",
            "available_servers": len(available_servers),
            "active_connections": connection_status["active_connections"],
            "total_tools": len(self._tools) if self._tools else 0,
            "discovery_summary": discovery_summary,
            "connection_status": connection_status
        }


class KevGenADKAgent:
    """
    Main ADK agent for KevGen-MCP that orchestrates creative multimedia workflows
    using multiple MCP servers and Google ADK capabilities.
    """
    
    def __init__(self, config: ADKAgentConfig):
        self.config = config
        
        # Initialize MCP components
        self.error_handler = MCPErrorHandler()
        self.discovery = MCPServerDiscovery(config, self.error_handler)
        self.connection_manager = MCPConnectionManager(config, self.discovery, self.error_handler)
        
        # ADK components
        self.agent: Optional[Agent] = None
        self.mcp_toolset: Optional[KevGenMCPToolset] = None
        
        # State management
        self._initialized = False
        self._shutdown = False
        
    async def initialize(self) -> None:
        """Initialize the ADK agent with MCP integration."""
        if self._initialized:
            logger.warning("Agent already initialized")
            return
        
        try:
            logger.info("Initializing KevGen ADK Agent...")
            
            # Setup logging
            self.config.setup_logging()
            
            # Load MCP server configurations
            self.config.load_mcp_servers_config()
            
            # Validate configuration
            validation_errors = self.config.validate()
            if validation_errors:
                raise ValueError(f"Configuration validation failed: {'; '.join(validation_errors)}")
            
            # Start server discovery
            logger.info("Starting MCP server discovery...")
            available_servers = await self.discovery.discover_available_servers()
            
            if not available_servers:
                logger.warning("No MCP servers discovered - agent will have limited functionality")
            else:
                logger.info(f"Discovered {len(available_servers)} available MCP servers")
            
            # Start health monitoring
            self.discovery.start_health_monitoring()
            
            # Create MCP toolset
            self.mcp_toolset = KevGenMCPToolset(
                self.connection_manager, 
                self.discovery, 
                self.config
            )
            await self.mcp_toolset.initialize()
            
            # Create ADK agent
            self.agent = Agent(
                name="KevGen-MCP-Agent",
                description="Creative multimedia assistant powered by Google ADK and MCP servers",
                system_prompt=self._get_system_prompt(),
                toolsets=[self.mcp_toolset]
            )
            
            # Register the agent
            AgentRegistry.register_agent(self.agent)
            
            self._initialized = True
            logger.info("KevGen ADK Agent initialization complete")
            
        except Exception as e:
            logger.error(f"Failed to initialize ADK agent: {e}")
            logger.debug(traceback.format_exc())
            await self.shutdown()
            raise
    
    def _get_system_prompt(self) -> str:
        """Generate the system prompt for the ADK agent."""
        available_servers = self.discovery.get_available_servers()
        
        capabilities = set()
        for server in available_servers.values():
            if server.capabilities:
                capabilities.update(server.capabilities)
        
        capability_list = ', '.join(sorted(capabilities)) if capabilities else "limited (no servers available)"
        
        return f"""You are KevGen, a creative multimedia assistant powered by Google ADK and multiple specialized MCP servers.

Your capabilities include: {capability_list}

You can help users with:
- Image generation and editing (Imagen 3/4)
- Video generation from text and images (Veo)
- Music generation from text prompts (Lyria)
- High-quality text-to-speech (Chirp3-HD)
- Audio and video editing and compositing
- Multimodal AI assistance (Gemini)

Available MCP servers: {', '.join(available_servers.keys()) if available_servers else 'None'}

Guidelines:
1. Always try to understand the user's creative intent
2. Suggest appropriate combinations of tools for complex workflows
3. Provide helpful guidance on multimedia creation best practices
4. If a server is unavailable, gracefully suggest alternatives
5. Be creative and inspiring while maintaining technical accuracy
6. Explain your process and reasoning to help users learn

You have access to specialized tools through the MCP servers. Use them creatively to fulfill user requests.
"""
    
    async def process_request(self, user_input: str, context: Optional[Dict[str, Any]] = None) -> str:
        """
        Process a user request through the ADK agent.
        
        Args:
            user_input: The user's request or query
            context: Optional context information
            
        Returns:
            Agent's response as a string
        """
        if not self._initialized:
            raise RuntimeError("Agent not initialized. Call initialize() first.")
        
        if not self.agent:
            raise RuntimeError("ADK agent not created")
        
        try:
            # Add context if provided
            full_context = {
                "available_servers": list(self.discovery.get_available_servers().keys()),
                "server_capabilities": self._get_server_capabilities_summary(),
                **(context or {})
            }
            
            # Process through ADK agent
            response = await self.agent.process(
                user_input, 
                context=full_context
            )
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing request: {e}")
            logger.debug(traceback.format_exc())
            
            # Provide a helpful error response
            return f"I encountered an error while processing your request: {str(e)}. Please try again or rephrase your request."
    
    def _get_server_capabilities_summary(self) -> Dict[str, List[str]]:
        """Get a summary of capabilities by server."""
        available_servers = self.discovery.get_available_servers()
        return {
            name: server.capabilities or []
            for name, server in available_servers.items()
        }
    
    async def get_available_tools(self) -> Dict[str, List[Dict[str, Any]]]:
        """Get all available tools from MCP servers."""
        if not self.mcp_toolset:
            return {}
        
        return self.mcp_toolset._tools_cache or {}
    
    async def execute_workflow(self, workflow_definition: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a complex workflow across multiple MCP servers.
        
        Args:
            workflow_definition: Definition of the workflow steps
            
        Returns:
            Workflow execution results
        """
        workflow_id = workflow_definition.get("id", "unknown")
        logger.info(f"Executing workflow: {workflow_id}")
        
        try:
            results = {"workflow_id": workflow_id, "steps": [], "status": "success"}
            
            steps = workflow_definition.get("steps", [])
            for i, step in enumerate(steps):
                step_name = step.get("name", f"step_{i}")
                logger.info(f"Executing workflow step: {step_name}")
                
                try:
                    # Execute the step
                    if step.get("type") == "tool_call":
                        step_result = await self.connection_manager.execute_tool_call(
                            step["tool"],
                            step.get("arguments", {}),
                            preferred_server=step.get("server"),
                            capability_filter=step.get("capability")
                        )
                    else:
                        raise ValueError(f"Unknown step type: {step.get('type')}")
                    
                    results["steps"].append({
                        "name": step_name,
                        "status": "success",
                        "result": step_result
                    })
                    
                    logger.info(f"Workflow step {step_name} completed successfully")
                    
                except Exception as e:
                    logger.error(f"Workflow step {step_name} failed: {e}")
                    results["steps"].append({
                        "name": step_name,
                        "status": "failed",
                        "error": str(e)
                    })
                    
                    # Check if workflow should continue on error
                    if not step.get("continue_on_error", False):
                        results["status"] = "failed"
                        break
            
            return results
            
        except Exception as e:
            logger.error(f"Workflow {workflow_id} failed: {e}")
            return {
                "workflow_id": workflow_id,
                "status": "failed",
                "error": str(e)
            }
    
    async def get_health_status(self) -> Dict[str, Any]:
        """Get comprehensive health status of the agent and all components."""
        try:
            # Get component health statuses
            mcp_health = await self.mcp_toolset.health_check() if self.mcp_toolset else {}
            error_summary = self.error_handler.get_error_summary()
            
            # Overall health determination
            is_healthy = (
                self._initialized and 
                not self._shutdown and 
                mcp_health.get("status") == "healthy"
            )
            
            return {
                "status": "healthy" if is_healthy else "unhealthy",
                "initialized": self._initialized,
                "shutdown": self._shutdown,
                "mcp_integration": mcp_health,
                "error_summary": error_summary,
                "agent_info": {
                    "name": self.agent.name if self.agent else None,
                    "toolsets": len(self.agent.toolsets) if self.agent else 0
                }
            }
            
        except Exception as e:
            logger.error(f"Failed to get health status: {e}")
            return {
                "status": "unhealthy",
                "error": str(e)
            }
    
    async def refresh_servers(self) -> Dict[str, Any]:
        """Refresh server discovery and toolset."""
        try:
            logger.info("Refreshing MCP servers...")
            
            # Force rediscovery
            available_servers = await self.discovery.discover_available_servers(force_refresh=True)
            
            # Refresh toolset
            if self.mcp_toolset:
                await self.mcp_toolset._refresh_tools()
            
            return {
                "status": "success",
                "available_servers": len(available_servers),
                "servers": list(available_servers.keys())
            }
            
        except Exception as e:
            logger.error(f"Failed to refresh servers: {e}")
            return {
                "status": "failed",
                "error": str(e)
            }
    
    async def shutdown(self) -> None:
        """Shutdown the agent and clean up all resources."""
        if self._shutdown:
            return
        
        self._shutdown = True
        logger.info("Shutting down KevGen ADK Agent...")
        
        try:
            # Stop health monitoring
            if self.discovery:
                await self.discovery.stop_health_monitoring()
            
            # Shutdown connection manager
            if self.connection_manager:
                await self.connection_manager.shutdown()
            
            # Unregister agent
            if self.agent:
                try:
                    AgentRegistry.unregister_agent(self.agent.name)
                except:
                    pass
            
            logger.info("KevGen ADK Agent shutdown complete")
            
        except Exception as e:
            logger.error(f"Error during shutdown: {e}")
    
    async def __aenter__(self):
        """Async context manager entry."""
        await self.initialize()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.shutdown()


# Convenience function for creating and initializing the agent
async def create_kevgen_agent(config_file: Optional[str] = None, 
                             env_file: Optional[str] = None) -> KevGenADKAgent:
    """
    Create and initialize a KevGen ADK agent.
    
    Args:
        config_file: Path to MCP servers config file (optional)
        env_file: Path to .env file (optional)
        
    Returns:
        Initialized KevGen ADK agent
    """
    # Load configuration
    config = ADKAgentConfig.load_from_env(env_file)
    
    if config_file:
        config.load_mcp_servers_config(Path(config_file))
    else:
        config.load_mcp_servers_config()
    
    # Create and initialize agent
    agent = KevGenADKAgent(config)
    await agent.initialize()
    
    return agent


# Example usage and testing
async def main():
    """Example usage of the KevGen ADK agent."""
    try:
        # Create agent
        agent = await create_kevgen_agent()
        
        # Test health status
        health = await agent.get_health_status()
        print(f"Agent health: {health}")
        
        # Test available tools
        tools = await agent.get_available_tools()
        print(f"Available tools: {list(tools.keys())}")
        
        # Example request
        response = await agent.process_request(
            "Help me create an image of a sunset over mountains"
        )
        print(f"Response: {response}")
        
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    except Exception as e:
        logger.error(f"Error: {e}")
    finally:
        if 'agent' in locals():
            await agent.shutdown()


if __name__ == "__main__":
    asyncio.run(main())