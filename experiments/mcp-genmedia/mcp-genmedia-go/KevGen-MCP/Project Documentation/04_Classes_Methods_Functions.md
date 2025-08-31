# Classes, Methods, and Functions Reference

## Core Component Documentation

This document provides detailed documentation of all classes, methods, and functions in the KevGen-MCP project.

## ADK Agent Module (`adk_agent/`)

### Configuration Management (`adk_agent/config.py`)

#### Classes

##### `MCPServerConfig`
**Type:** `@dataclass`  
**Purpose:** Configuration for a single MCP server instance.

**Attributes:**
- `name: str` - Server identifier
- `command: str` - Executable command for the server
- `transport: str = "stdio"` - Communication transport method
- `timeout: int = 120` - Connection timeout in seconds
- `capabilities: List[str]` - List of server capabilities
- `description: str = ""` - Human-readable server description
- `priority: str = "medium"` - Server priority (high/medium/low)
- `health_check_method: str = "tools/list"` - Health check endpoint
- `enabled: bool = True` - Whether server is enabled
- `args: List[str]` - Additional command arguments
- `env: Dict[str, str]` - Environment variables for server

##### `GlobalServerSettings`
**Type:** `@dataclass`  
**Purpose:** Global configuration settings for MCP server management.

**Attributes:**
- `max_concurrent_connections: int = 3` - Maximum simultaneous connections
- `connection_retry_attempts: int = 3` - Number of retry attempts
- `connection_retry_delay: int = 2` - Delay between retries (seconds)
- `health_check_interval: int = 30` - Health check frequency (seconds)
- `auto_reconnect: bool = True` - Enable automatic reconnection
- `log_server_communication: bool = False` - Log server communications

##### `ADKAgentConfig`
**Type:** `@dataclass`  
**Purpose:** Main configuration class containing all agent settings.

**Key Attributes:**
- **Google Cloud:** `project_id`, `location`, `genmedia_bucket`
- **ADK Settings:** `google_genai_use_vertexai`, `gemini_api_key`
- **Application:** `streamlit_server_port`, `debug_mode`, `log_level`
- **MCP Configuration:** `mcp_server_timeout`, `mcp_health_check_interval`
- **Media Settings:** `max_file_size_mb`, `supported_*_formats`
- **Security:** `enable_content_filtering`, `rate_limit_per_hour`

**Methods:**

###### `load_from_env(cls, env_file: Optional[str] = None) -> ADKAgentConfig`
**Type:** Class method  
**Purpose:** Load configuration from environment variables and .env file.

**Parameters:**
- `env_file` - Optional path to .env file

**Returns:** Configured `ADKAgentConfig` instance

**Implementation Details:**
- Loads environment variables using `python-dotenv`
- Provides sensible defaults for all configuration values
- Handles type conversion (string to int/bool)
- Supports comma-separated lists for format specifications

###### `load_mcp_servers_config(self, config_file: Optional[Path] = None) -> None`
**Purpose:** Load MCP server configurations from YAML file.

**Parameters:**
- `config_file` - Path to YAML configuration file (defaults to `config/mcp_servers.yaml`)

**Behavior:**
- Parses YAML configuration file
- Creates `MCPServerConfig` instances for each server
- Loads global server settings
- Provides detailed error logging on failure

###### `get_enabled_servers(self) -> Dict[str, MCPServerConfig]`
**Purpose:** Filter and return only enabled server configurations.

**Returns:** Dictionary of enabled servers keyed by name

###### `get_servers_by_capability(self, capability: str) -> Dict[str, MCPServerConfig]`
**Purpose:** Find servers that support a specific capability.

**Parameters:**
- `capability` - The capability to filter by (e.g., "image_generation")

**Returns:** Dictionary of matching server configurations

###### `validate(self) -> List[str]`
**Purpose:** Validate configuration and return any errors.

**Returns:** List of validation error messages (empty if valid)

**Validation Checks:**
- Required Google Cloud settings
- MCP server configuration completeness
- Numeric value ranges
- File format specifications

###### `setup_logging(self) -> None`
**Purpose:** Configure structured logging based on configuration.

**Features:**
- Colored console output with timestamps
- Configurable log levels
- Optional file logging in debug mode
- Log rotation and retention policies

---

### Agent Core (`adk_agent/main_agent.py`)

#### Variables and Configuration

##### `project_id: str`
**Purpose:** Google Cloud project ID loaded from environment

##### MCP Toolset Instances
**Pattern:** Each server has a corresponding toolset instance

- `imagen_toolset: MCPToolset` - Image generation toolset
- `veo_toolset: MCPToolset` - Video generation toolset  
- `chirp3_toolset: MCPToolset` - Text-to-speech toolset
- `lyria_toolset: MCPToolset` - Music generation toolset
- `gemini_toolset: MCPToolset` - Multimodal AI toolset
- `avtool_toolset: MCPToolset` - Audio/video editing toolset

**Configuration Pattern:**
```python
MCPToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command="mcp-server-command",
            env=dict(os.environ, PROJECT_ID=project_id),
        ),
        timeout=<server_specific_timeout>,
    ),
)
```

##### `root_agent: LlmAgent`
**Purpose:** Main ADK agent instance that orchestrates all creative workflows.

**Configuration:**
- **Model:** `gemini-2.5-flash`
- **Name:** `kevgen_mcp_agent`
- **Tools:** All MCP toolsets
- **Instruction:** Comprehensive system prompt defining capabilities and behavior

---

### Arize Configuration (`adk_agent/arize_config.py`)

#### Functions

##### `setup_arize_tracing() -> Optional[TracerProvider]`
**Purpose:** Initialize Arize observability and OpenTelemetry tracing.

**Returns:** TracerProvider instance or None if setup fails

**Features:**
- Prevents duplicate initialization with global flag
- Configures Arize endpoint and authentication
- Sets up OpenTelemetry instrumentation
- Provides detailed configuration logging
- Graceful error handling with fallback

**Environment Variables Required:**
- `ARIZE_SPACE_ID` - Arize workspace identifier
- `ARIZE_API_KEY` - Arize API authentication key

**Implementation Details:**
- Uses `arize-otel` for Arize integration
- Configures gRPC transport to `otlp.arize.com`
- Sets up automatic Google ADK instrumentation
- Provides dashboard URL for monitoring

---

## MCP Integration Layer (`mcp_integration/`)

### Server Discovery (`mcp_integration/server_discovery.py`)

#### Classes

##### `MCPServerStatus`
**Type:** `@dataclass`  
**Purpose:** Represents the current status of an MCP server.

**Attributes:**
- `name: str` - Server identifier
- `available: bool` - Whether server is currently available
- `version: Optional[str]` - Server version information
- `capabilities: Optional[List[str]]` - Server capabilities
- `tools: Optional[List[str]]` - Available tools list
- `last_check: Optional[float]` - Timestamp of last health check
- `response_time: Optional[float]` - Last response time in seconds
- `error_message: Optional[str]` - Last error message if unavailable

##### `MCPServerDiscovery`
**Purpose:** Handles discovery and health monitoring of MCP servers.

**Constructor:**
```python
def __init__(self, config: ADKAgentConfig, error_handler: MCPErrorHandler)
```

**Key Attributes:**
- `config: ADKAgentConfig` - Configuration instance
- `error_handler: MCPErrorHandler` - Error handling instance
- `server_status: Dict[str, MCPServerStatus]` - Status cache
- `_discovery_lock: asyncio.Lock` - Prevents concurrent discovery
- `_health_check_task: Optional[asyncio.Task]` - Background monitoring task

**Methods:**

###### `discover_available_servers(self, force_refresh: bool = False) -> Dict[str, MCPServerStatus]`
**Purpose:** Discover which configured MCP servers are available.

**Parameters:**
- `force_refresh` - Ignore cached results and rediscover all servers

**Returns:** Dictionary of available servers and their status

**Implementation:**
- Parallel discovery for performance
- Caches results to avoid repeated expensive checks
- Handles server failures gracefully
- Provides detailed logging of discovery process

###### `_discover_server(self, server_name: str, server_config: MCPServerConfig) -> None`
**Purpose:** Discover a single MCP server and check its capabilities.

**Process:**
1. Check if server command exists in PATH
2. Perform comprehensive health check
3. Query server capabilities and tools
4. Update server status cache
5. Log discovery results

###### `_check_command_exists(self, command: str) -> bool`
**Purpose:** Check if a command exists in the system PATH.

**Implementation:**
- Uses `which` command for primary check
- Falls back to `shutil.which` for compatibility
- Handles timeouts and errors gracefully

###### `_perform_server_health_check(self, server_config: MCPServerConfig) -> Dict[str, Any]`
**Purpose:** Perform comprehensive health check on an MCP server.

**Returns:** Server information including version, capabilities, and tools

**Process:**
1. Start server subprocess with STDIO transport
2. Send MCP initialization request
3. Parse initialization response
4. Query available tools
5. Extract server metadata
6. Clean up subprocess

###### `get_servers_by_capability(self, capability: str) -> List[MCPServerStatus]`
**Purpose:** Get available servers that support a specific capability.

**Returns:** List of servers sorted by response time (fastest first)

###### `start_health_monitoring(self) -> None`
**Purpose:** Start continuous health monitoring of discovered servers.

**Features:**
- Configurable monitoring interval
- Background task execution
- Graceful shutdown handling
- Automatic status updates

---

### Connection Management (`mcp_integration/connection_manager.py`)

#### Classes

##### `MCPConnection`
**Purpose:** Represents a single connection to an MCP server.

**Key Features:**
- Connection lifecycle management
- Automatic reconnection on failure
- Request/response handling
- Connection pooling support

##### `MCPConnectionPool`
**Purpose:** Manages a pool of connections to a specific MCP server.

**Features:**
- Connection reuse and pooling
- Load balancing across connections
- Connection health monitoring
- Resource cleanup

##### `MCPConnectionManager`
**Purpose:** Central manager for all MCP server connections.

**Responsibilities:**
- Create and manage connection pools
- Route requests to appropriate servers
- Handle connection failures and recovery
- Provide connection statistics and monitoring

---

## Streamlit Application (`streamlit_app/`)

### Main Application (`streamlit_app/app.py`)

#### Functions

##### `initialize_agent() -> Optional[LlmAgent]`
**Type:** Cached function (`@st.cache_resource`)  
**Purpose:** Initialize the ADK agent with caching for performance.

**Returns:** Root agent instance or None on failure

**Features:**
- Streamlit resource caching prevents re-initialization
- Error handling with user-friendly messages
- Integration with agent configuration

##### `display_sidebar() -> None`
**Purpose:** Render the sidebar with server status and controls.

**Components:**
- **Server Status:** Real-time health monitoring display
- **Quick Actions:** Server refresh and chat clearing
- **Generation Stats:** Track user's creative output

**Implementation Details:**
- Uses Streamlit expanders for organized layout
- Real-time status updates from agent toolsets
- Interactive controls with immediate feedback

##### `main() -> None`
**Purpose:** Main application entry point and UI orchestration.

**Responsibilities:**
- Initialize session state variables
- Set up agent instance
- Render main UI components
- Handle navigation between tabs
- Manage user interactions

**UI Structure:**
- **Tab 1:** AI Assistant (multimodal chat)
- **Tab 2:** Image Studio (image-focused interface)
- **Tab 3:** Video Studio (video-focused interface)
- **Tab 4:** Audio Studio (audio-focused interface)

---

### Multimodal Interface (`streamlit_app/pages/multimodal.py`)

#### Functions

##### `render_page(agent: LlmAgent, media_focus: Optional[str] = None) -> None`
**Purpose:** Render the main chat interface for creative interactions.

**Parameters:**
- `agent` - The ADK agent instance
- `media_focus` - Optional focus on specific media type

**Features:**
- Chat message history management
- File upload handling
- Real-time response streaming
- Media content display
- Error handling and user feedback

**Implementation:**
- Streamlit chat elements for conversation flow
- Asynchronous agent interaction
- Progress indicators for long operations
- Media preview and download capabilities

---

## Media Handler (`media_handler/`)

### File Processing

#### Classes and Functions

**Purpose:** Handle various media formats and file operations.

**Key Capabilities:**
- File format validation
- Media format conversion
- Upload/download management
- Caching and optimization
- Integration with Google Cloud Storage

---

## Audio Integration (`audio_integration.py`)

### Audio Playback System

#### Classes

##### `AudioPlayer`
**Purpose:** Comprehensive audio playback system with GCS integration.

**Features:**
- Multiple playback backends (paplay, ffplay, system default)
- Google Cloud Storage integration
- Streaming and download modes
- Format support detection
- Error handling and fallbacks

#### Functions

##### `list_audio_files() -> List[Dict[str, Any]]`
**Purpose:** List available audio files from GCS bucket.

**Returns:** List of audio file metadata

##### `play_audio_file(filename: str) -> Dict[str, Any]`
**Purpose:** Play audio file using system audio player.

**Parameters:**
- `filename` - Name of audio file in GCS bucket

**Returns:** Playback status and metadata

##### `get_audio_stream_url(filename: str) -> str`
**Purpose:** Get streaming URL for audio file.

##### `download_audio_file(filename: str, local_path: str) -> Dict[str, str]`
**Purpose:** Download audio file to local system.

---

## Error Handling (`mcp_integration/error_handlers.py`)

### Exception Classes

#### `MCPError`
**Base class for all MCP-related errors.**

#### `MCPConnectionError`
**Connection-related failures (timeouts, network issues).**

#### `MCPServerError`
**Server-side errors (invalid responses, processing failures).**

#### `MCPTimeoutError`
**Operation timeout errors.**

### Error Handler Class

#### `MCPErrorHandler`
**Purpose:** Centralized error handling and recovery strategies.

**Methods:**
- `handle_connection_error()` - Connection failure recovery
- `handle_server_error()` - Server error processing
- `handle_timeout_error()` - Timeout handling and retry logic
- `get_fallback_servers()` - Alternative server selection

---

## Testing Infrastructure

### Test Files

#### `test_arize_tracing.py`
**Purpose:** Test Arize observability integration.

**Test Cases:**
- Tracing initialization
- Agent interaction tracing
- Error condition handling
- Dashboard integration

#### `test_capability_integration.py`
**Purpose:** Test MCP server integration and capabilities.

**Test Cases:**
- Server discovery
- Tool execution
- Multi-server workflows
- Error recovery

#### `test_audio.py`
**Purpose:** Test audio playback and integration.

**Test Cases:**
- Audio file listing
- Playback functionality
- Format support
- GCS integration

---

## Utility Functions

### Validation (`validate_structure.py`)

#### `validate_project_structure() -> bool`
**Purpose:** Validate project directory structure and dependencies.

**Checks:**
- Required directories exist
- Configuration files are valid
- Dependencies are installed
- Environment variables are set

### Development Tools

#### Code Quality
- **Black:** Code formatting with consistent style
- **isort:** Import sorting and organization
- **pytest:** Test execution and coverage

#### Deployment
- **UV:** Fast Python package management
- **Docker:** Containerization support
- **Cloud Run:** Google Cloud deployment

## Function Naming Conventions

### Patterns Used

1. **Public Methods:** `snake_case` with descriptive names
2. **Private Methods:** Leading underscore `_private_method`
3. **Class Methods:** `@classmethod` decorator with `cls` parameter
4. **Static Methods:** `@staticmethod` decorator when appropriate
5. **Async Methods:** `async def` with `_async` suffix when needed

### Error Handling Patterns

1. **Exception Propagation:** Specific exception types for different error categories
2. **Logging:** Comprehensive logging at appropriate levels
3. **Recovery:** Automatic retry and fallback mechanisms
4. **User Communication:** Clear error messages in UI

### Performance Patterns

1. **Caching:** `@st.cache_resource` for expensive operations
2. **Async Operations:** Non-blocking I/O for server communications
3. **Connection Pooling:** Reuse connections for efficiency
4. **Lazy Loading:** Initialize resources only when needed
