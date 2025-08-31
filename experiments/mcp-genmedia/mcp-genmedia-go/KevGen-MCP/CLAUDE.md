# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

KevGen-MCP is an AI Creative Studio built with Google's ADK (Agent Development Kit) and Streamlit. It orchestrates multiple MCP (Model Context Protocol) servers for multimedia generation including image, video, music, voice synthesis, and audio/video editing capabilities.

## Architecture

The project follows a modular architecture with three main components:

- **ADK Agent Core** (`adk_agent/`): Google ADK-based agent that orchestrates MCP servers with hardcoded toolsets for imagen, veo, chirp3, lyria, gemini, and avtool servers
- **MCP Integration Layer** (`mcp_integration/`): Dynamic server discovery, connection management, and health monitoring with sophisticated fallback mechanisms
- **Streamlit UI** (`streamlit_app/`): Enhanced chat interface with onboarding, progress tracking, and workflow guidance components

Key architectural patterns:
- Singleton pattern for Arize tracing observability
- Async/await throughout MCP integration layer for concurrent operations
- Dynamic server discovery with health checks and fallback server selection
- Component-based Streamlit UI with modular page structure

## Essential Commands

### Environment Setup
```bash
# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies (project uses pyproject.toml)
pip install -e .
# OR legacy requirements.txt
pip install -r requirements.txt
```

### Running the Application
```bash
# Main Streamlit application
streamlit run streamlit_app/app_enhanced.py

# Simple test applications
python test_app.py
python play_song.py <filename>
```

### Testing
```bash
# Run tests (pytest configured in pyproject.toml)
pytest

# Individual test files
python test_capability_integration.py
python test_arize_tracing.py
python test_audio.py
```

### Development Workflow
```bash
# Code formatting (dependencies defined in pyproject.toml)
black .
isort .

# Validate project structure
python validate_structure.py
```

## Required Environment Variables

All configurations use environment variables loaded via `python-dotenv`:

```bash
# Google Cloud Configuration (required)
PROJECT_ID=your-google-cloud-project-id
LOCATION=us-central1
GENMEDIA_BUCKET=your-gcs-bucket

# ADK Configuration
GOOGLE_GENAI_USE_VERTEXAI=True
GEMINI_API_KEY=your-gemini-api-key

# Application Configuration
STREAMLIT_SERVER_PORT=8501
DEBUG_MODE=false
LOG_LEVEL=INFO

# Arize Observability (optional)
ARIZE_API_KEY=your-arize-key
ARIZE_SPACE_KEY=your-space-key
```

## MCP Server Integration

The application is designed to work with 6 MCP servers from the parent Go workspace:
- `mcp-imagen-go`: Image generation (Imagen 3/4)
- `mcp-veo-go`: Video generation and editing
- `mcp-chirp3-go`: Text-to-speech with multiple voices  
- `mcp-lyria-go`: Music generation and composition
- `mcp-gemini-go`: Multimodal AI assistance
- `mcp-avtool-go`: Audio/video manipulation with ffmpeg

Each server is configured with:
- stdio transport protocol
- Custom timeouts (60-300s depending on operation complexity)
- Environment variable injection (PROJECT_ID required)
- Health check monitoring with automatic failover

## Key Configuration Files

- `pyproject.toml`: Main project configuration with dependencies and pytest settings
- `requirements.txt`: Legacy dependency specification
- `adk_agent/config.py`: ADK agent and MCP server configuration management
- `adk_agent/arize_config.py`: Observability tracing setup (singleton pattern)
- `mcp_integration/server_discovery.py`: Dynamic server discovery and health monitoring

## Development Patterns

### MCP Integration
- All MCP operations use async/await patterns
- Server discovery includes comprehensive health checks and error handling
- Fallback server selection based on response times and capabilities
- Continuous health monitoring with configurable intervals

### UI Components
- Modular component system in `streamlit_app/components/`
- Enhanced user experience with onboarding, progress tracking, and contextual hints
- Workflow guidance system for complex multi-step operations

### Error Handling
- Comprehensive error handling in `mcp_integration/error_handlers.py`
- Custom exception types for different failure scenarios
- Graceful degradation when servers are unavailable

### Observability
- Arize integration for tracing and monitoring (`adk_agent/arize_config.py`)
- Structured logging with loguru
- Health check metrics and server performance monitoring