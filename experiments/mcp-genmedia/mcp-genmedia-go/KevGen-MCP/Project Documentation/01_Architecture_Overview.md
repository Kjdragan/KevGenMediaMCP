# KevGen-MCP Architecture Overview

## System Architecture

KevGen-MCP is a sophisticated multimedia generation platform built on a microservices-inspired architecture that orchestrates multiple MCP (Model Context Protocol) servers through Google's ADK (Agent Development Kit) framework.

### High-Level Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────────┐
│   Streamlit UI  │────│   ADK Agent      │────│  MCP Server Pool    │
│                 │    │   (Orchestrator) │    │                     │
│ - Chat Interface│    │                  │    │ ┌─────────────────┐ │
│ - Media Display │    │ - Tool Selection │    │ │ mcp-imagen-go   │ │
│ - Server Status │    │ - Workflow Chain │    │ │ mcp-veo-go      │ │
│ - File Upload   │    │ - Error Handling │    │ │ mcp-lyria-go    │ │
└─────────────────┘    │ - Arize Tracing  │    │ │ mcp-chirp3-go   │ │
                       └──────────────────┘    │ │ mcp-gemini-go   │ │
                                               │ │ mcp-avtool-go   │ │
┌─────────────────┐    ┌──────────────────┐    └─────────────────────┘
│ Configuration   │────│ MCP Integration  │    
│                 │    │                  │    ┌─────────────────────┐
│ - Server Config │    │ - Discovery      │────│ Google Cloud APIs   │
│ - Environment   │    │ - Health Checks  │    │                     │
│ - Capabilities  │    │ - Connection Mgmt│    │ - Vertex AI         │
└─────────────────┘    └──────────────────┘    │ - Cloud Storage     │
                                               │ - AI Platform       │
                                               └─────────────────────┘
```

## Core Components

### 1. ADK Agent Core (`adk_agent/`)
The central orchestrator that manages all creative workflows and tool interactions.

**Key Files:**
- `main_agent.py` - Primary agent configuration with MCP toolsets
- `arize_config.py` - Observability and tracing setup
- `config.py` - Agent configuration management

**Responsibilities:**
- Orchestrate multi-step creative workflows
- Route requests to appropriate MCP servers
- Handle tool selection and chaining
- Manage error recovery and fallbacks
- Provide observability through Arize tracing

### 2. MCP Integration Layer (`mcp_integration/`)
Handles dynamic discovery, connection management, and health monitoring of MCP servers.

**Key Files:**
- `server_discovery.py` - Server discovery and capability detection
- `connection_manager.py` - Connection pooling and lifecycle management
- `error_handlers.py` - Comprehensive error handling strategies

**Responsibilities:**
- Discover available MCP servers at runtime
- Perform health checks and capability detection
- Manage connection pools and timeouts
- Handle server failures and recovery
- Provide fallback server selection

### 3. Streamlit UI (`streamlit_app/`)
Modern web interface providing chat-based interaction with multimedia support.

**Key Files:**
- `app.py` - Main application entry point
- `pages/multimodal.py` - Chat interface implementation
- `components/` - Reusable UI components

**Responsibilities:**
- Provide intuitive chat interface
- Display generated multimedia content
- Show real-time server status
- Handle file uploads and downloads
- Manage user sessions and state

### 4. Media Handler (`media_handler/`)
Specialized utilities for processing and managing multimedia files.

**Responsibilities:**
- Handle various media formats (images, videos, audio)
- Manage file uploads and downloads
- Provide format conversion utilities
- Cache and optimize media delivery

### 5. Configuration System (`config/`)
Centralized configuration management for servers, capabilities, and environment settings.

**Key Files:**
- `mcp_servers.yaml` - Server definitions and capabilities
- Environment variables (`.env`) - Runtime configuration

## Data Flow Architecture

### Request Processing Flow

```mermaid
sequenceDiagram
    participant U as User
    participant ST as Streamlit UI
    participant ADK as ADK Agent
    participant MCP as MCP Integration
    participant S1 as MCP Server 1
    participant S2 as MCP Server 2
    participant GC as Google Cloud

    U->>ST: Submit creative request
    ST->>ADK: Process request
    ADK->>MCP: Discover available servers
    MCP->>S1: Health check
    MCP->>S2: Health check
    MCP-->>ADK: Available servers & capabilities
    
    ADK->>ADK: Plan workflow steps
    ADK->>S1: Execute tool (e.g., generate image)
    S1->>GC: API call (Imagen)
    GC-->>S1: Generated content
    S1-->>ADK: Tool response
    
    ADK->>S2: Execute tool (e.g., create video)
    S2->>GC: API call (Veo)
    GC-->>S2: Generated content
    S2-->>ADK: Tool response
    
    ADK-->>ST: Complete workflow result
    ST-->>U: Display multimedia content
```

### Server Discovery Flow

```mermaid
flowchart TD
    A[Application Start] --> B[Load Configuration]
    B --> C[Initialize MCP Discovery]
    C --> D[Check Server Commands]
    D --> E{Command Exists?}
    E -->|No| F[Mark Unavailable]
    E -->|Yes| G[Perform Health Check]
    G --> H{Health Check Pass?}
    H -->|No| F
    H -->|Yes| I[Query Capabilities]
    I --> J[Cache Server Status]
    J --> K[Start Health Monitoring]
    F --> L[Continue with Available Servers]
    K --> L
    L --> M[Agent Ready]
```

## Technology Stack

### Core Framework
- **Google ADK**: Agent orchestration and tool management
- **Streamlit**: Web application framework
- **Python 3.10+**: Primary programming language

### MCP Servers (Go-based)
- **mcp-imagen-go**: Image generation via Imagen 3/4
- **mcp-veo-go**: Video generation via Veo
- **mcp-lyria-go**: Music generation via Lyria
- **mcp-chirp3-go**: Text-to-speech via Chirp3-HD
- **mcp-gemini-go**: Multimodal AI via Gemini
- **mcp-avtool-go**: Audio/video editing utilities

### Cloud Services
- **Google Cloud Vertex AI**: AI model APIs
- **Google Cloud Storage**: Media file storage
- **Google AI Platform**: Model serving infrastructure

### Observability
- **Arize**: AI observability and tracing
- **OpenTelemetry**: Distributed tracing
- **Loguru**: Structured logging

### Development Tools
- **UV**: Fast Python package management
- **Black**: Code formatting
- **isort**: Import sorting
- **pytest**: Testing framework

## Design Patterns

### 1. Microservices Architecture
Each creative capability is provided by an independent MCP server, allowing for:
- Independent scaling and deployment
- Technology diversity (Go servers, Python orchestrator)
- Fault isolation and graceful degradation

### 2. Dynamic Service Discovery
Servers are discovered at runtime rather than hardcoded, enabling:
- Flexible deployment configurations
- Automatic adaptation to available resources
- Easy addition of new capabilities

### 3. Circuit Breaker Pattern
Implemented in error handling to:
- Prevent cascading failures
- Provide fallback options
- Enable automatic recovery

### 4. Observer Pattern
Used for health monitoring and status updates:
- Real-time server status in UI
- Automatic failover on server issues
- Proactive health monitoring

### 5. Chain of Responsibility
For multi-step workflows:
- Sequential tool execution
- Context passing between steps
- Error handling at each stage

## Scalability Considerations

### Horizontal Scaling
- Multiple MCP server instances can be deployed
- Load balancing across server instances
- Independent scaling of UI and backend components

### Performance Optimization
- Connection pooling for MCP servers
- Caching of server capabilities and status
- Asynchronous processing for long-running operations
- Media file streaming and optimization

### Resource Management
- Configurable timeouts and retry policies
- Memory-efficient media handling
- Graceful degradation under load
- Health-based traffic routing

## Security Architecture

### Authentication & Authorization
- Google Cloud IAM integration
- Service account-based authentication
- Scoped API access permissions

### Data Protection
- Encrypted communication with Google Cloud APIs
- Secure handling of generated media files
- Environment-based configuration management
- No hardcoded credentials or API keys

### Network Security
- STDIO-based MCP communication (local process isolation)
- HTTPS for all external API calls
- Configurable network timeouts and limits
