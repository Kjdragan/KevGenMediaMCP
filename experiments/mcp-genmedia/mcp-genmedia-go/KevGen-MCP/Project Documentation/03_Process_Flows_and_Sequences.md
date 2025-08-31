# Process Flows and Sequence Diagrams

## Major System Processes

This document outlines the key processes in KevGen-MCP with detailed sequence diagrams and qualitative analysis.

## 1. Application Startup and Initialization

### Startup Sequence

```mermaid
sequenceDiagram
    participant Main as main.py
    participant ST as Streamlit App
    participant ADK as ADK Agent
    participant AZ as Arize Config
    participant MCP as MCP Integration
    participant Servers as MCP Servers

    Main->>ST: Launch Streamlit
    ST->>ST: Load environment variables
    ST->>ADK: Import root_agent
    ADK->>AZ: setup_arize_tracing()
    AZ->>AZ: Initialize OpenTelemetry
    AZ->>AZ: Configure Arize endpoint
    AZ-->>ADK: Tracing configured
    
    ADK->>ADK: Create MCP toolsets
    loop For each server
        ADK->>MCP: Create MCPToolset
        MCP->>Servers: Check command availability
        Servers-->>MCP: Command status
        MCP-->>ADK: Toolset ready/failed
    end
    
    ADK->>ADK: Initialize LlmAgent
    ADK-->>ST: Agent ready
    ST->>ST: Initialize UI components
    ST->>ST: Start health monitoring
    ST-->>Main: Application ready
```

### Qualitative Analysis

**Initialization Strategy:**
The application follows a fail-fast initialization pattern where critical components (Arize tracing, MCP servers) are validated during startup. This ensures that any configuration issues are detected early rather than during user interactions.

**Error Handling:**
- Missing MCP server binaries are detected but don't prevent startup
- Arize tracing failures are logged but don't block the application
- The system gracefully degrades functionality based on available servers

**Performance Considerations:**
- MCP toolset creation is done synchronously during startup to ensure deterministic behavior
- Server health checks are lightweight command existence checks
- Full server discovery is deferred until first user interaction

---

## 2. Server Discovery and Health Monitoring

### Discovery Process

```mermaid
sequenceDiagram
    participant UI as Streamlit UI
    participant ADK as ADK Agent
    participant SD as Server Discovery
    participant CM as Connection Manager
    participant S1 as MCP Server 1
    participant S2 as MCP Server 2
    participant GC as Google Cloud

    UI->>ADK: User interaction triggers discovery
    ADK->>SD: discover_available_servers()
    SD->>SD: Load server configuration
    
    par Parallel Discovery
        SD->>CM: Check server 1
        CM->>S1: which mcp-imagen-go
        S1-->>CM: Command exists
        CM->>S1: Start process & health check
        S1->>GC: Validate API access
        GC-->>S1: Access confirmed
        S1-->>CM: Health check passed
        CM-->>SD: Server 1 available
    and
        SD->>CM: Check server 2
        CM->>S2: which mcp-veo-go
        S2-->>CM: Command not found
        CM-->>SD: Server 2 unavailable
    end
    
    SD->>SD: Cache server status
    SD->>SD: Start health monitoring loop
    SD-->>ADK: Available servers list
    ADK-->>UI: Update server status display
    
    loop Health Monitoring (every 30s)
        SD->>CM: Perform health checks
        CM->>S1: Quick health check
        S1-->>CM: Status response
        CM-->>SD: Updated status
        SD->>UI: Broadcast status update
    end
```

### Qualitative Analysis

**Discovery Strategy:**
The system uses parallel discovery to minimize startup time. Each server is checked independently, allowing fast servers to become available immediately while slow or failing servers don't block the process.

**Health Monitoring:**
- Continuous monitoring ensures real-time status updates
- Failed servers are automatically retried with exponential backoff
- Health checks are lightweight to minimize resource usage
- Status changes trigger immediate UI updates

**Resilience Features:**
- Server failures don't cascade to other servers
- Discovery continues even if some servers are permanently unavailable
- Cached status prevents repeated expensive checks
- Graceful degradation maintains functionality with partial server availability

---

## 3. Creative Workflow Execution

### Multi-Step Creative Process

```mermaid
sequenceDiagram
    participant User as User
    participant UI as Streamlit UI
    participant ADK as ADK Agent
    participant Img as Imagen Server
    participant Veo as Veo Server
    participant Lyr as Lyria Server
    participant AV as AVTool Server
    participant GCS as Google Cloud Storage

    User->>UI: "Create a video of a sunset with music"
    UI->>ADK: Process creative request
    ADK->>ADK: Analyze intent & plan workflow
    ADK->>ADK: Determine: Image → Video → Music → Combine
    
    Note over ADK: Step 1: Generate base image
    ADK->>Img: generate_image("sunset scene")
    Img->>Img: Call Imagen API
    Img->>GCS: Upload generated image
    GCS-->>Img: Image URL
    Img-->>ADK: Image result + metadata
    
    Note over ADK: Step 2: Create video from image
    ADK->>Veo: generate_video_from_image(image_url)
    Veo->>Veo: Call Veo API with image
    Veo->>GCS: Upload generated video
    GCS-->>Veo: Video URL
    Veo-->>ADK: Video result + metadata
    
    Note over ADK: Step 3: Generate background music
    ADK->>Lyr: generate_music("ambient sunset music")
    Lyr->>Lyr: Call Lyria API
    Lyr->>GCS: Upload generated audio
    GCS-->>Lyr: Audio URL
    Lyr-->>ADK: Audio result + metadata
    
    Note over ADK: Step 4: Combine video and audio
    ADK->>AV: add_audio_to_video(video_url, audio_url)
    AV->>GCS: Download video and audio
    GCS-->>AV: Media files
    AV->>AV: FFmpeg processing
    AV->>GCS: Upload final video
    GCS-->>AV: Final video URL
    AV-->>ADK: Combined result
    
    ADK-->>UI: Complete workflow result
    UI->>UI: Display final video with controls
    UI-->>User: Present multimedia result
```

### Qualitative Analysis

**Workflow Orchestration:**
The ADK agent acts as an intelligent orchestrator, analyzing user intent and determining the optimal sequence of operations. It handles context passing between tools and manages intermediate results.

**Error Recovery:**
- Each step includes timeout and retry logic
- Failed steps can trigger alternative approaches (e.g., different servers)
- Partial results are preserved to avoid recomputing expensive operations
- User is informed of progress and any issues encountered

**Resource Management:**
- Large media files are handled via GCS URLs rather than direct transfer
- Temporary files are cleaned up after processing
- Memory usage is optimized through streaming where possible
- Concurrent operations are limited to prevent resource exhaustion

---

## 4. Error Handling and Recovery

### Error Propagation and Recovery

```mermaid
sequenceDiagram
    participant UI as Streamlit UI
    participant ADK as ADK Agent
    participant EH as Error Handler
    participant SD as Server Discovery
    participant S1 as Primary Server
    participant S2 as Fallback Server
    participant Arize as Arize Tracing

    UI->>ADK: Execute tool request
    ADK->>S1: Call primary server tool
    S1-->>ADK: Connection timeout
    
    ADK->>EH: Handle MCPTimeoutError
    EH->>Arize: Log error with context
    EH->>SD: Get fallback servers
    SD-->>EH: Available fallback list
    
    EH->>S2: Retry with fallback server
    S2-->>EH: Tool execution success
    EH-->>ADK: Recovery successful
    
    ADK->>SD: Update server health status
    SD->>SD: Mark S1 as degraded
    SD->>UI: Broadcast status update
    
    ADK-->>UI: Return result with recovery note
    UI-->>User: Display result + "Used fallback server"
```

### Qualitative Analysis

**Error Classification:**
The system categorizes errors into recoverable (timeouts, temporary failures) and non-recoverable (missing servers, invalid configurations) types, enabling appropriate response strategies.

**Recovery Strategies:**
- **Automatic Retry**: Transient errors trigger automatic retry with exponential backoff
- **Server Fallback**: Failed servers are replaced with alternatives having the same capability
- **Graceful Degradation**: Missing capabilities are disabled in the UI rather than causing failures
- **User Communication**: Clear error messages explain what happened and what alternatives are available

**Observability:**
- All errors are traced through Arize for analysis
- Error patterns help identify systemic issues
- Recovery success rates are monitored
- User impact is minimized through proactive error handling

---

## 5. Real-time Status Updates

### Status Broadcasting System

```mermaid
sequenceDiagram
    participant HM as Health Monitor
    participant SD as Server Discovery
    participant UI as Streamlit UI
    participant User as User
    participant Cache as Status Cache

    loop Every 30 seconds
        HM->>SD: Perform health checks
        SD->>SD: Check all servers
        SD->>Cache: Update status cache
        
        alt Status Changed
            SD->>UI: Broadcast status update
            UI->>UI: Update server status display
            UI->>UI: Adjust available features
            UI-->>User: Visual status indicators
        else No Change
            SD->>SD: Continue monitoring
        end
    end
    
    Note over UI: User interaction
    User->>UI: Request server status
    UI->>Cache: Get cached status
    Cache-->>UI: Current status
    UI-->>User: Real-time status display
```

### Qualitative Analysis

**Real-time Updates:**
The system provides immediate feedback on server availability, allowing users to understand current capabilities and make informed decisions about their creative requests.

**Caching Strategy:**
- Status information is cached to prevent excessive health checks
- Cache invalidation ensures users see current information
- Lazy loading reduces startup time
- Background updates maintain freshness

**User Experience:**
- Visual indicators show server status at a glance
- Unavailable features are clearly marked
- Alternative options are suggested when primary servers are down
- Progress indicators show long-running operations

---

## 6. Media File Management

### File Processing Pipeline

```mermaid
sequenceDiagram
    participant User as User
    participant UI as Streamlit UI
    participant MH as Media Handler
    participant GCS as Google Cloud Storage
    participant Server as MCP Server
    participant Cache as Local Cache

    User->>UI: Upload media file
    UI->>MH: Process uploaded file
    MH->>MH: Validate file format & size
    MH->>Cache: Store temporary file
    MH->>GCS: Upload to bucket
    GCS-->>MH: File URL
    MH-->>UI: File ready for processing
    
    UI->>Server: Process media (file_url)
    Server->>GCS: Download file
    GCS-->>Server: File data
    Server->>Server: Process media
    Server->>GCS: Upload result
    GCS-->>Server: Result URL
    Server-->>UI: Processing complete
    
    UI->>MH: Prepare for display
    MH->>GCS: Get optimized version
    GCS-->>MH: Optimized media
    MH->>Cache: Cache for quick access
    MH-->>UI: Media ready for display
    UI-->>User: Display processed media
```

### Qualitative Analysis

**File Management Strategy:**
The system uses a hybrid approach with local caching for immediate access and cloud storage for persistence and sharing between services.

**Performance Optimization:**
- Files are validated before expensive processing
- Multiple format variants are maintained for different use cases
- Caching reduces repeated downloads
- Streaming is used for large files to minimize memory usage

**Security and Compliance:**
- All file transfers use secure protocols
- Temporary files are cleaned up automatically
- Access controls prevent unauthorized file access
- Content policies are enforced during upload and processing

## Process Performance Characteristics

### Typical Operation Times

| Process | Duration | Factors |
|---------|----------|---------|
| Application Startup | 3-5 seconds | Server discovery, tracing setup |
| Server Discovery | 2-10 seconds | Number of servers, network latency |
| Image Generation | 10-30 seconds | Model complexity, resolution |
| Video Generation | 60-180 seconds | Duration, resolution, complexity |
| Music Generation | 30-120 seconds | Length, complexity, style |
| Audio/Video Editing | 5-60 seconds | File size, operation complexity |
| Health Check Cycle | 1-3 seconds | Server responsiveness |

### Scalability Considerations

**Concurrent Operations:**
- Maximum 3 concurrent MCP connections (configurable)
- Request queuing for overload situations
- Resource-based throttling to prevent system overload

**Memory Management:**
- Streaming for large media files
- Automatic cleanup of temporary files
- Configurable cache sizes
- Memory usage monitoring and alerts

**Network Optimization:**
- Connection pooling for frequently used servers
- Compression for large data transfers
- CDN integration for media delivery
- Bandwidth usage monitoring
