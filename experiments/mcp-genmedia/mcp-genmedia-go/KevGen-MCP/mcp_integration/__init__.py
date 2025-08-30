"""
MCP Integration Package

This package provides integration with Model Context Protocol (MCP) servers,
including server discovery, connection management, and error handling for
the KevGen-MCP ADK agent.

Key components:
- ServerDiscovery: Dynamic discovery of available MCP servers
- ConnectionManager: Management of MCP server connections and lifecycle
- ErrorHandlers: Comprehensive error handling and recovery mechanisms
"""

from .server_discovery import MCPServerDiscovery
from .connection_manager import MCPConnectionManager
from .error_handlers import (
    MCPError,
    MCPConnectionError,
    MCPTimeoutError,
    MCPServerError,
    MCPErrorHandler
)

__version__ = "1.0.0"

__all__ = [
    "MCPServerDiscovery",
    "MCPConnectionManager",
    "MCPError",
    "MCPConnectionError", 
    "MCPTimeoutError",
    "MCPServerError",
    "MCPErrorHandler",
]