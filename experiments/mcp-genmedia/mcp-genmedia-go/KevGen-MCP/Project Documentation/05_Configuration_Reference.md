# Configuration Reference

## Configuration System Overview

KevGen-MCP uses a multi-layered configuration system combining environment variables, YAML files, and runtime settings to provide flexible deployment and operation.

## Environment Variables (`.env`)

### Required Configuration

#### Google Cloud Settings
```bash
# Google Cloud Project Configuration
PROJECT_ID=your-google-cloud-project-id
LOCATION=us-central1
GENMEDIA_BUCKET=your-gcs-bucket-name

# ADK Configuration  
GOOGLE_GENAI_USE_VERTEXAI=True
GEMINI_API_KEY=your-gemini-api-key
```

#### Arize Observability (Optional)
```bash
# Arize Tracing Configuration
ARIZE_SPACE_ID=your-arize-space-id
ARIZE_API_KEY=your-arize-api-key
```

### Optional Configuration

#### Application Settings
```bash
# Streamlit Configuration
STREAMLIT_SERVER_PORT=8501

# Logging and Debug
DEBUG_MODE=false
LOG_LEVEL=INFO
```

#### MCP Server Settings
```bash
# Server Discovery and Health
MCP_SERVER_TIMEOUT=300
MCP_DISCOVER_RETRY_ATTEMPTS=3
MCP_HEALTH_CHECK_INTERVAL=30
```

#### Media Processing
```bash
# File Size and Format Limits
MAX_FILE_SIZE_MB=100
SUPPORTED_IMAGE_FORMATS=jpg,jpeg,png,gif,webp
SUPPORTED_VIDEO_FORMATS=mp4,mov,avi,mkv
SUPPORTED_AUDIO_FORMATS=mp3,wav,flac,aac
```

#### Security and Rate Limiting
```bash
# Content and Security
ENABLE_CONTENT_FILTERING=true
MAX_CONCURRENT_GENERATIONS=5
RATE_LIMIT_PER_HOUR=100
```

---

## MCP Server Configuration (`config/mcp_servers.yaml`)

### Server Definitions

#### Complete Server Configuration Example
```yaml
servers:
  imagen:
    command: "mcp-imagen-go"
    transport: "stdio"
    timeout: 120
    capabilities:
      - "image_generation"
      - "image_editing"
    description: "Imagen 3/4 image generation and editing"
    priority: "high"
    health_check_method: "tools/list"
    enabled: true
    args: []
    env: {}
```

#### Server Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `command` | string | required | Executable command for the server |
| `transport` | string | "stdio" | Communication transport method |
| `timeout` | integer | 120 | Connection timeout in seconds |
| `capabilities` | array | [] | List of server capabilities |
| `description` | string | "" | Human-readable description |
| `priority` | string | "medium" | Server priority (high/medium/low) |
| `health_check_method` | string | "tools/list" | Health check endpoint |
| `enabled` | boolean | true | Whether server is enabled |
| `args` | array | [] | Additional command arguments |
| `env` | object | {} | Environment variables for server |

### All Server Configurations

#### Imagen Server (Image Generation)
```yaml
imagen:
  command: "mcp-imagen-go"
  transport: "stdio"
  timeout: 120
  capabilities:
    - "image_generation"
    - "image_editing"
  description: "Imagen 3/4 image generation and editing"
  priority: "high"
  health_check_method: "tools/list"
```

#### Veo Server (Video Generation)
```yaml
veo:
  command: "mcp-veo-go"
  transport: "stdio"
  timeout: 300
  capabilities:
    - "text_to_video"
    - "image_to_video"
  description: "Veo video generation from text and images"
  priority: "high"
  health_check_method: "tools/list"
```

#### Lyria Server (Music Generation)
```yaml
lyria:
  command: "mcp-lyria-go"
  transport: "stdio"
  timeout: 180
  capabilities:
    - "music_generation"
  description: "Lyria music generation from text prompts"
  priority: "medium"
  health_check_method: "tools/list"
```

#### Chirp3 Server (Text-to-Speech)
```yaml
chirp3:
  command: "mcp-chirp3-go"
  transport: "stdio"
  timeout: 60
  capabilities:
    - "text_to_speech"
    - "voice_synthesis"
  description: "Chirp3-HD high-quality text-to-speech"
  priority: "medium"
  health_check_method: "tools/list"
```

#### Gemini Server (Multimodal AI)
```yaml
gemini:
  command: "mcp-gemini-go"
  transport: "stdio"
  timeout: 90
  capabilities:
    - "multimodal_ai"
    - "text_generation"
    - "image_understanding"
  description: "Gemini multimodal AI assistance"
  priority: "high"
  health_check_method: "tools/list"
```

#### AVTool Server (Audio/Video Editing)
```yaml
avtool:
  command: "mcp-avtool-go"
  transport: "stdio"
  timeout: 240
  capabilities:
    - "audio_editing"
    - "video_editing"
    - "format_conversion"
  description: "Audio/video compositing and manipulation"
  priority: "medium"
  health_check_method: "tools/list"
```

### Global Server Settings
```yaml
global_settings:
  max_concurrent_connections: 3
  connection_retry_attempts: 3
  connection_retry_delay: 2
  health_check_interval: 30
  auto_reconnect: true
  log_server_communication: false
```

#### Global Settings Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `max_concurrent_connections` | integer | 3 | Maximum simultaneous server connections |
| `connection_retry_attempts` | integer | 3 | Number of retry attempts on failure |
| `connection_retry_delay` | integer | 2 | Delay between retries (seconds) |
| `health_check_interval` | integer | 30 | Health check frequency (seconds) |
| `auto_reconnect` | boolean | true | Enable automatic reconnection |
| `log_server_communication` | boolean | false | Log detailed server communications |

---

## Python Configuration (`pyproject.toml`)

### Project Metadata
```toml
[project]
name = "kevgen-mcp"
version = "0.1.0"
description = "AI Creative Studio with MCP integration"
readme = "README.md"
requires-python = ">=3.10"
```

### Dependencies
```toml
dependencies = [
    "aiofiles>=24.1.0",
    "arize-otel>=0.10.0",
    "black>=25.1.0",
    "google-adk>=1.13.0",
    "httpx>=0.28.1",
    "isort>=6.0.1",
    "loguru>=0.7.3",
    "numpy>=2.2.6",
    "openinference-instrumentation-google-adk>=0.1.3",
    "pandas>=2.3.2",
    "pydantic>=2.11.7",
    "pytest>=8.4.1",
    "pytest-asyncio>=1.1.0",
    "python-dotenv>=1.1.1",
    "python-multipart>=0.0.20",
    "pyyaml>=6.0.2",
    "requests>=2.32.5",
    "streamlit>=1.49.1",
]
```

---

## Configuration Loading Process

### Initialization Sequence

1. **Environment Loading**
   ```python
   # Load from .env file if present
   load_dotenv()
   
   # Create configuration instance
   config = ADKAgentConfig.load_from_env()
   ```

2. **MCP Server Configuration**
   ```python
   # Load server definitions
   config.load_mcp_servers_config()
   
   # Validate configuration
   errors = config.validate()
   if errors:
       raise ConfigurationError(errors)
   ```

3. **Logging Setup**
   ```python
   # Configure logging based on settings
   config.setup_logging()
   ```

### Configuration Validation

#### Required Settings Check
- `PROJECT_ID` must be set
- `GENMEDIA_BUCKET` must be configured
- At least one MCP server must be enabled
- Server commands must be valid
- Numeric values must be positive

#### Validation Error Examples
```python
errors = [
    "PROJECT_ID is required but not set",
    "No MCP servers are enabled", 
    "Server 'imagen' has no command specified",
    "Invalid max_file_size_mb: -1"
]
```

---

## Runtime Configuration

### Dynamic Server Discovery

The system automatically discovers available MCP servers at runtime:

```python
# Server discovery process
discovery = MCPServerDiscovery(config, error_handler)
available_servers = await discovery.discover_available_servers()

# Filter by capability
image_servers = discovery.get_servers_by_capability("image_generation")
```

### Configuration Override Patterns

#### Environment-Specific Overrides
```bash
# Development
DEBUG_MODE=true
LOG_LEVEL=DEBUG
MCP_HEALTH_CHECK_INTERVAL=10

# Production  
DEBUG_MODE=false
LOG_LEVEL=INFO
MCP_HEALTH_CHECK_INTERVAL=60
```

#### Server-Specific Environment Variables
```bash
# Override timeout for specific server
MCP_IMAGEN_TIMEOUT=180
MCP_VEO_TIMEOUT=600

# Disable specific servers
MCP_LYRIA_ENABLED=false
```

---

## Configuration Best Practices

### Security

1. **Never commit `.env` files** - Use `.env.example` as template
2. **Use environment-specific configurations** - Different settings for dev/prod
3. **Rotate API keys regularly** - Update Gemini and Arize keys
4. **Limit file sizes** - Prevent resource exhaustion
5. **Enable content filtering** - Ensure appropriate content generation

### Performance

1. **Optimize timeouts** - Balance responsiveness with reliability
2. **Limit concurrent connections** - Prevent resource overload
3. **Configure health check intervals** - Balance monitoring with overhead
4. **Set appropriate retry policies** - Handle transient failures gracefully

### Monitoring

1. **Enable Arize tracing** - Monitor agent performance and errors
2. **Configure appropriate log levels** - Balance detail with performance
3. **Monitor server health** - Track availability and response times
4. **Set up alerts** - Notify on configuration or server issues

### Development

1. **Use debug mode** - Enable detailed logging and file output
2. **Lower health check intervals** - Faster feedback during development
3. **Enable server communication logging** - Debug MCP protocol issues
4. **Test with minimal server sets** - Validate graceful degradation

---

## Configuration Templates

### Development Environment (`.env.development`)
```bash
# Development Configuration
PROJECT_ID=dev-project-id
LOCATION=us-central1
GENMEDIA_BUCKET=dev-bucket

GOOGLE_GENAI_USE_VERTEXAI=True
GEMINI_API_KEY=dev-api-key

DEBUG_MODE=true
LOG_LEVEL=DEBUG
STREAMLIT_SERVER_PORT=8501

MCP_HEALTH_CHECK_INTERVAL=10
MAX_CONCURRENT_GENERATIONS=2
```

### Production Environment (`.env.production`)
```bash
# Production Configuration
PROJECT_ID=prod-project-id
LOCATION=us-central1
GENMEDIA_BUCKET=prod-bucket

GOOGLE_GENAI_USE_VERTEXAI=True
GEMINI_API_KEY=prod-api-key

DEBUG_MODE=false
LOG_LEVEL=INFO
STREAMLIT_SERVER_PORT=8080

MCP_HEALTH_CHECK_INTERVAL=60
MAX_CONCURRENT_GENERATIONS=10
RATE_LIMIT_PER_HOUR=500

# Arize Observability
ARIZE_SPACE_ID=prod-space-id
ARIZE_API_KEY=prod-arize-key
```

### Minimal Configuration (`.env.minimal`)
```bash
# Minimal Required Configuration
PROJECT_ID=your-project-id
GENMEDIA_BUCKET=your-bucket
GOOGLE_GENAI_USE_VERTEXAI=True
GEMINI_API_KEY=your-api-key
```

---

## Troubleshooting Configuration Issues

### Common Problems

#### Missing Environment Variables
```
Error: PROJECT_ID is required but not set
Solution: Add PROJECT_ID=your-project-id to .env file
```

#### Invalid Server Commands
```
Error: Server 'imagen' has no command specified
Solution: Ensure mcp-imagen-go is in PATH or update command path
```

#### Connection Timeouts
```
Error: Health check timeout after 120s
Solution: Increase timeout in mcp_servers.yaml or check server availability
```

#### Permission Issues
```
Error: Access denied to Google Cloud APIs
Solution: Verify service account permissions and API enablement
```

### Configuration Validation

Use the built-in validation to check configuration:

```python
config = ADKAgentConfig.load_from_env()
config.load_mcp_servers_config()

errors = config.validate()
if errors:
    for error in errors:
        print(f"Configuration Error: {error}")
```

### Debug Configuration Loading

Enable debug logging to troubleshoot configuration issues:

```bash
DEBUG_MODE=true
LOG_LEVEL=DEBUG
```

This will provide detailed information about:
- Environment variable loading
- Configuration file parsing
- Server discovery process
- Validation results
- Runtime configuration changes
