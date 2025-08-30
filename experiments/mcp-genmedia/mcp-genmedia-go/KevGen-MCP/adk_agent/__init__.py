"""
KevGen-MCP ADK Agent Package

This package contains the core Google ADK agent implementation for orchestrating
multiple MCP (Model Context Protocol) servers in creative multimedia workflows.

The agent provides:
- Dynamic discovery and management of MCP servers
- Integrated multimedia generation capabilities
- Error handling and graceful degradation
- Async-first architecture for scalable operations
"""

from .config import ADKAgentConfig
from .main_agent import KevGenADKAgent

__version__ = "1.0.0"
__author__ = "KevGen-MCP Team"

__all__ = [
    "ADKAgentConfig",
    "KevGenADKAgent",
]