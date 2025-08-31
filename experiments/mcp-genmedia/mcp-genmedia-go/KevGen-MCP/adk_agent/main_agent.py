"""
KevGen-MCP ADK Agent

Simple ADK agent implementation that integrates with MCP servers for multimedia generation.
Includes Arize AX observability for monitoring and debugging.
"""

import os
from dotenv import load_dotenv
from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool.mcp_toolset import (
    MCPToolset,
    StdioConnectionParams,
    StdioServerParameters,
)

# Load environment variables
load_dotenv()

# Set up Arize observability (must be done before creating the agent)
from .arize_config import setup_arize_tracing
setup_arize_tracing()

project_id = os.getenv("PROJECT_ID")

# Create MCP Toolsets for available servers
imagen_toolset = MCPToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command="mcp-imagen-go",
            env=dict(os.environ, PROJECT_ID=project_id),
        ),
        timeout=60,
    ),
)

veo_toolset = MCPToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command="mcp-veo-go",
            env=dict(os.environ, PROJECT_ID=project_id),
        ),
        timeout=120,
    ),
)

chirp3_toolset = MCPToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command="mcp-chirp3-go",
            env=dict(os.environ, PROJECT_ID=project_id),
        ),
        timeout=60,
    ),
)

lyria_toolset = MCPToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command="mcp-lyria-go",
            env=dict(os.environ, PROJECT_ID=project_id),
        ),
        timeout=120,
    ),
)

gemini_toolset = MCPToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command="mcp-gemini-go",
            env=dict(os.environ, PROJECT_ID=project_id),
        ),
        timeout=60,
    ),
)

avtool_toolset = MCPToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command="mcp-avtool-go",
            env=dict(os.environ, PROJECT_ID=project_id),
        ),
        timeout=60,
    ),
)

# Create the main agent
root_agent = LlmAgent(
    model='gemini-2.5-flash',
    name='kevgen_mcp_agent',
    instruction="""You are KevGen, a creative multimedia assistant with access to powerful generative AI tools. You can help users create:

- Images using Imagen models
- Videos using Veo models  
- Music using Lyria models
- Voice synthesis using Chirp3-HD
- Audio/video editing using AVTool
- Multimodal content using Gemini

Always be helpful, creative, and provide clear explanations of what you're doing. When generating content, describe the process and offer suggestions for improvements or variations.""",
    tools=[imagen_toolset, veo_toolset, chirp3_toolset, lyria_toolset, gemini_toolset, avtool_toolset],
)