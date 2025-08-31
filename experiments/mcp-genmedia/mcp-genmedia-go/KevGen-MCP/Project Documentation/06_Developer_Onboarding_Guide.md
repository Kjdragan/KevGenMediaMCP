# Developer Onboarding Guide

## Welcome to KevGen-MCP

This guide will help you get up to speed with the KevGen-MCP project - a sophisticated multimedia generation platform that orchestrates multiple MCP servers through Google's ADK framework.

## Prerequisites

### Required Knowledge
- **Python 3.10+** - Primary development language
- **Google Cloud Platform** - Vertex AI APIs and Cloud Storage
- **Streamlit** - Web application framework
- **Async Programming** - Understanding of asyncio patterns
- **YAML/JSON** - Configuration file formats
- **Git** - Version control and collaboration

### System Requirements
- **Operating System:** Linux (primary), macOS, Windows (WSL recommended)
- **Python:** 3.10 or higher
- **Memory:** 8GB RAM minimum (16GB recommended)
- **Storage:** 10GB free space for dependencies and media files
- **Network:** Stable internet connection for Google Cloud APIs

## Quick Start Setup

### 1. Environment Setup

```bash
# Clone the repository (if not already done)
cd KevGen-MCP

# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies using UV (recommended)
pip install uv
uv pip install -r requirements.txt

# Alternative: Standard pip installation
pip install -r requirements.txt
```

### 2. Configuration Setup

```bash
# Copy environment template
cp .env.example .env

# Edit configuration (use your preferred editor)
nano .env
```

**Required `.env` configuration:**
```bash
PROJECT_ID=your-google-cloud-project-id
LOCATION=us-central1
GENMEDIA_BUCKET=your-gcs-bucket-name
GOOGLE_GENAI_USE_VERTEXAI=True
GEMINI_API_KEY=your-gemini-api-key
```

### 3. Google Cloud Setup

```bash
# Install Google Cloud CLI (if not installed)
curl https://sdk.cloud.google.com | bash
exec -l $SHELL

# Authenticate with Google Cloud
gcloud auth login
gcloud config set project your-project-id

# Enable required APIs
gcloud services enable aiplatform.googleapis.com
gcloud services enable storage.googleapis.com
gcloud services enable generativelanguage.googleapis.com

# Create GCS bucket for media storage
gsutil mb gs://your-gcs-bucket-name
```

### 4. MCP Server Installation

Install the required MCP servers (Go binaries):

```bash
# Install Go MCP servers (these should be in your PATH)
# Note: Actual installation depends on your deployment method

# Verify servers are available
which mcp-imagen-go
which mcp-veo-go
which mcp-lyria-go
which mcp-chirp3-go
which mcp-gemini-go
which mcp-avtool-go
```

### 5. Verify Installation

```bash
# Run validation script
python validate_structure.py

# Test Arize tracing (optional)
python test_arize_tracing.py

# Start the application
streamlit run streamlit_app/app.py
```

## Project Structure Deep Dive

### Core Directories

```
KevGen-MCP/
├── adk_agent/              # ADK agent implementation
│   ├── main_agent.py       # Primary agent configuration
│   ├── config.py           # Configuration management
│   └── arize_config.py     # Observability setup
├── mcp_integration/        # MCP server integration layer
│   ├── server_discovery.py # Server discovery and health monitoring
│   ├── connection_manager.py # Connection pooling and management
│   └── error_handlers.py   # Error handling strategies
├── streamlit_app/          # Web application
│   ├── app.py              # Main application entry point
│   └── pages/              # UI components and pages
├── media_handler/          # Media processing utilities
├── config/                 # Configuration files
│   └── mcp_servers.yaml    # Server definitions
├── audio_integration.py    # Audio playback system
├── play_song.py           # Command-line audio player
└── Project Documentation/ # Comprehensive documentation
```

### Key Files to Understand

1. **`adk_agent/main_agent.py`** - Heart of the system, defines the ADK agent and MCP toolsets
2. **`streamlit_app/app.py`** - Main UI entry point with server status and navigation
3. **`config/mcp_servers.yaml`** - Server configuration and capabilities
4. **`mcp_integration/server_discovery.py`** - Dynamic server discovery logic
5. **`.env`** - Environment configuration (never commit this file)

## Development Workflow

### Daily Development Process

1. **Start Development Session**
   ```bash
   cd KevGen-MCP
   source .venv/bin/activate
   git pull origin main
   ```

2. **Check System Status**
   ```bash
   python validate_structure.py
   streamlit run streamlit_app/app.py --server.port 8502
   ```

3. **Make Changes**
   - Follow the coding standards (see below)
   - Test changes incrementally
   - Update documentation as needed

4. **Test Changes**
   ```bash
   # Run specific tests
   python test_capability_integration.py
   python test_arize_tracing.py
   
   # Test audio functionality
   python test_audio.py
   
   # Manual testing via Streamlit UI
   ```

5. **Code Quality**
   ```bash
   # Format code
   black .
   isort .
   
   # Run tests
   pytest tests/ -v
   ```

### Git Workflow

```bash
# Create feature branch
git checkout -b feature/your-feature-name

# Make commits with clear messages
git add .
git commit -m "feat: add new MCP server integration"

# Push and create pull request
git push origin feature/your-feature-name
```

## Coding Standards

### Python Style Guide

1. **PEP 8 Compliance** - Use Black for automatic formatting
2. **Type Hints** - Always include type annotations
3. **Docstrings** - Document all classes and public methods
4. **Error Handling** - Use specific exception types
5. **Async/Await** - Use async patterns for I/O operations

### Code Examples

#### Function Documentation
```python
async def discover_available_servers(self, force_refresh: bool = False) -> Dict[str, MCPServerStatus]:
    """
    Discover which configured MCP servers are available.
    
    Args:
        force_refresh: If True, ignore cached results and rediscover all servers
        
    Returns:
        Dictionary of available servers and their status
        
    Raises:
        MCPConnectionError: If server discovery fails
    """
```

#### Error Handling Pattern
```python
try:
    result = await server_operation()
except MCPTimeoutError as e:
    logger.warning(f"Server timeout: {e}")
    fallback_servers = self.get_fallback_servers(capability)
    result = await self.retry_with_fallback(fallback_servers)
except MCPConnectionError as e:
    logger.error(f"Connection failed: {e}")
    raise
```

#### Configuration Loading
```python
@dataclass
class ServerConfig:
    name: str
    command: str
    timeout: int = 120
    enabled: bool = True
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ServerConfig":
        return cls(**data)
```

### File Organization

1. **Imports** - Standard library, third-party, local imports (separated by blank lines)
2. **Constants** - Module-level constants at the top
3. **Classes** - One primary class per file when possible
4. **Functions** - Related functions grouped together
5. **Main Block** - Use `if __name__ == "__main__":` for scripts

## Testing Strategy

### Test Categories

1. **Unit Tests** - Individual function/method testing
2. **Integration Tests** - MCP server integration testing
3. **End-to-End Tests** - Complete workflow testing
4. **Performance Tests** - Response time and resource usage

### Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
python test_capability_integration.py

# Run with coverage
pytest tests/ --cov=adk_agent --cov-report=html
```

### Test Writing Guidelines

```python
import pytest
import asyncio
from unittest.mock import Mock, patch

@pytest.mark.asyncio
async def test_server_discovery():
    """Test MCP server discovery functionality."""
    config = ADKAgentConfig.load_from_env()
    discovery = MCPServerDiscovery(config, Mock())
    
    servers = await discovery.discover_available_servers()
    
    assert isinstance(servers, dict)
    assert len(servers) >= 0  # May be empty if no servers available
```

## Debugging Guide

### Common Issues and Solutions

#### 1. Server Not Found
```
Error: Command 'mcp-imagen-go' not found
```
**Solution:** Ensure MCP server binaries are in PATH or update `mcp_servers.yaml` with full paths.

#### 2. Connection Timeouts
```
Error: Health check timeout after 120s
```
**Solutions:**
- Check server availability: `which mcp-imagen-go`
- Increase timeout in configuration
- Verify Google Cloud API access
- Check network connectivity

#### 3. Authentication Issues
```
Error: Access denied to Google Cloud APIs
```
**Solutions:**
- Verify `PROJECT_ID` in `.env`
- Check Google Cloud authentication: `gcloud auth list`
- Ensure APIs are enabled: `gcloud services list --enabled`
- Verify service account permissions

#### 4. Import Errors
```
Error: ModuleNotFoundError: No module named 'google.adk'
```
**Solution:** Reinstall dependencies: `pip install -r requirements.txt`

### Debugging Tools

#### 1. Enable Debug Mode
```bash
# In .env file
DEBUG_MODE=true
LOG_LEVEL=DEBUG
```

#### 2. Server Status Monitoring
```python
# Check server status programmatically
from adk_agent.main_agent import root_agent

# View available toolsets
for toolset in root_agent.toolsets:
    print(f"Toolset: {toolset.name}")
```

#### 3. Arize Tracing
```bash
# Test tracing functionality
python test_arize_tracing.py

# View traces at: https://app.arize.com
```

#### 4. Manual Server Testing
```bash
# Test individual MCP server
echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' | mcp-imagen-go
```

## Advanced Topics

### Adding New MCP Servers

1. **Update Configuration**
   ```yaml
   # In config/mcp_servers.yaml
   new_server:
     command: "mcp-new-server"
     timeout: 120
     capabilities:
       - "new_capability"
     description: "New server description"
     priority: "medium"
   ```

2. **Create Toolset**
   ```python
   # In adk_agent/main_agent.py
   new_server_toolset = MCPToolset(
       connection_params=StdioConnectionParams(
           server_params=StdioServerParameters(
               command="mcp-new-server",
               env=dict(os.environ, PROJECT_ID=project_id),
           ),
           timeout=120,
       ),
   )
   ```

3. **Update Agent**
   ```python
   # Add to root_agent tools list
   tools=[..., new_server_toolset]
   ```

### Custom Error Handling

```python
class CustomMCPError(MCPError):
    """Custom error for specific use cases."""
    pass

async def handle_custom_error(operation):
    try:
        return await operation()
    except CustomMCPError as e:
        logger.error(f"Custom error: {e}")
        # Implement custom recovery logic
        return await fallback_operation()
```

### Performance Optimization

1. **Connection Pooling** - Reuse MCP connections
2. **Caching** - Cache server status and capabilities
3. **Async Operations** - Use asyncio for concurrent operations
4. **Resource Management** - Clean up temporary files and connections

## Audio System Integration

The project includes comprehensive audio playback capabilities:

### Audio Components
- **`audio_player.py`** - Full-featured GCS audio player
- **`play_song.py`** - Command-line audio playback tool
- **`audio_integration.py`** - ADK agent integration
- **`web_audio_player.py`** - Flask web interface

### Audio Usage
```bash
# Play generated music directly
python3 play_song.py lyria_output_filename.wav

# List available audio files
python3 -c "from audio_integration import list_audio_files; print(list_audio_files())"
```

### Audio Tools in Agent
The ADK agent includes these audio tools:
- `list_audio_files` - List available audio files from GCS
- `play_audio_file` - Play audio using system player
- `get_audio_stream_url` - Get streaming URL for audio
- `download_audio_file` - Download audio to local system

## Getting Help

### Documentation Resources
1. **Project Documentation/** - Comprehensive technical documentation
2. **README.md** - Project overview and quick start
3. **Code Comments** - Inline documentation in source files
4. **Type Hints** - Function signatures and return types

### Debugging Resources
1. **Logs** - Check console output and log files
2. **Arize Dashboard** - Monitor agent performance and errors
3. **Server Status** - Real-time status in Streamlit UI
4. **Health Checks** - Automated server monitoring

### Development Best Practices
1. **Start Small** - Make incremental changes
2. **Test Early** - Test changes as you make them
3. **Document Changes** - Update documentation with code changes
4. **Ask Questions** - Don't hesitate to seek clarification
5. **Follow Patterns** - Use existing code patterns as examples

## Next Steps

After completing this onboarding:

1. **Explore the Codebase** - Read through key files to understand the architecture
2. **Run the Application** - Start Streamlit and interact with the system
3. **Make a Small Change** - Try adding a simple feature or fixing a minor issue
4. **Read Documentation** - Review the comprehensive documentation in `Project Documentation/`
5. **Join Development** - Start contributing to the project roadmap

Welcome to the KevGen-MCP development team! 🎨🚀
