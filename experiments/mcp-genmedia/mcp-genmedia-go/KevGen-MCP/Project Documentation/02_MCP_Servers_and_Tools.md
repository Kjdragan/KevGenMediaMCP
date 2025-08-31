# MCP Servers and Tools Reference

## Overview

KevGen-MCP integrates with six specialized MCP servers, each providing distinct creative capabilities. All servers are implemented in Go and communicate via the Model Context Protocol (MCP) using STDIO transport.

## Server Specifications

### 1. mcp-imagen-go (Image Generation)

**Command:** `mcp-imagen-go`  
**Timeout:** 120 seconds  
**Priority:** High  
**Transport:** STDIO  

**Capabilities:**
- `image_generation` - Generate images from text descriptions
- `image_editing` - Edit and modify existing images

**Available Tools:**
- `generate_image` - Create images using Imagen 3/4 models
- `edit_image` - Modify existing images with text prompts
- `upscale_image` - Enhance image resolution and quality

**Model Support:**
- Imagen 3 Fast
- Imagen 3 
- Imagen 4 (when available)

**Input Parameters:**
- Text prompts (up to 2048 characters)
- Aspect ratios (1:1, 4:3, 16:9, 9:16, etc.)
- Style modifiers (photorealistic, artistic, cartoon, etc.)
- Safety filters and content policies

**Output Formats:**
- PNG (primary)
- JPEG (compressed)
- WebP (optimized)

---

### 2. mcp-veo-go (Video Generation)

**Command:** `mcp-veo-go`  
**Timeout:** 300 seconds (5 minutes)  
**Priority:** High  
**Transport:** STDIO  

**Capabilities:**
- `text_to_video` - Generate videos from text descriptions
- `image_to_video` - Create videos from input images

**Available Tools:**
- `generate_video_from_text` - Create videos using text prompts
- `generate_video_from_image` - Animate static images into videos
- `extend_video` - Extend existing video clips

**Model Support:**
- Veo 1 (primary model)
- Various resolution and duration options

**Input Parameters:**
- Text prompts (detailed scene descriptions)
- Duration (2-10 seconds typically)
- Resolution (720p, 1080p)
- Frame rate (24fps, 30fps)
- Camera movements and transitions

**Output Formats:**
- MP4 (H.264 encoding)
- WebM (for web optimization)

---

### 3. mcp-lyria-go (Music Generation)

**Command:** `mcp-lyria-go`  
**Timeout:** 180 seconds (3 minutes)  
**Priority:** Medium  
**Transport:** STDIO  

**Capabilities:**
- `music_generation` - Compose original music from text descriptions

**Available Tools:**
- `generate_music` - Create instrumental music tracks
- `generate_song_with_vocals` - Create songs with AI-generated vocals
- `extend_music` - Extend existing musical compositions

**Model Support:**
- Lyria (Google's music generation model)
- Various genres and styles

**Input Parameters:**
- Musical style/genre (classical, jazz, rock, electronic, etc.)
- Mood descriptors (upbeat, melancholic, energetic, calm)
- Instrumentation preferences
- Duration (30 seconds to 2 minutes)
- Key signature and tempo hints

**Output Formats:**
- WAV (high quality, uncompressed)
- MP3 (compressed for distribution)
- FLAC (lossless compression)

**Audio Playback Integration:**
- Command-line player: `python3 play_song.py <filename>`
- Web-based audio player interface
- GCS bucket integration for file storage

---

### 4. mcp-chirp3-go (Text-to-Speech)

**Command:** `mcp-chirp3-go`  
**Timeout:** 60 seconds  
**Priority:** Medium  
**Transport:** STDIO  

**Capabilities:**
- `text_to_speech` - Convert text to natural speech
- `voice_synthesis` - Generate speech with specific voice characteristics

**Available Tools:**
- `synthesize_speech` - Convert text to speech audio
- `list_voices` - Get available voice options
- `clone_voice` - Create custom voice profiles (if supported)

**Voice Support:**
- 1118+ Chirp3-HD voices cached
- Multiple languages and accents
- Various age groups and genders
- Emotional tone variations

**Input Parameters:**
- Text content (up to 5000 characters)
- Voice selection (by ID or characteristics)
- Speaking rate (0.25x to 4.0x)
- Pitch adjustments
- Audio effects and processing

**Output Formats:**
- WAV (uncompressed)
- MP3 (various bitrates)
- OGG (open format)

---

### 5. mcp-gemini-go (Multimodal AI)

**Command:** `mcp-gemini-go`  
**Timeout:** 90 seconds  
**Priority:** High  
**Transport:** STDIO  

**Capabilities:**
- `multimodal_ai` - Process text, images, and other media
- `text_generation` - Generate and edit text content
- `image_understanding` - Analyze and describe images

**Available Tools:**
- `generate_text` - Create text content with context
- `analyze_image` - Understand and describe image content
- `multimodal_chat` - Interactive conversation with media support
- `code_generation` - Generate and review code
- `translation` - Translate text between languages

**Model Support:**
- Gemini 2.5 Flash (primary)
- Gemini Pro (for complex tasks)
- Context window: Up to 1M tokens

**Input Parameters:**
- Text prompts and conversations
- Image files (JPEG, PNG, WebP)
- Document analysis
- Code review and generation
- Multi-turn conversations

**Output Formats:**
- Plain text responses
- Structured data (JSON, YAML)
- Code snippets with syntax highlighting
- Markdown formatted content

---

### 6. mcp-avtool-go (Audio/Video Editing)

**Command:** `mcp-avtool-go`  
**Timeout:** 240 seconds (4 minutes)  
**Priority:** Medium  
**Transport:** STDIO  

**Capabilities:**
- `audio_editing` - Edit and process audio files
- `video_editing` - Edit and process video files  
- `format_conversion` - Convert between media formats

**Available Tools:**
- `trim_audio` - Cut audio segments
- `merge_audio` - Combine multiple audio files
- `convert_audio_format` - Change audio file formats
- `trim_video` - Cut video segments
- `merge_video` - Combine multiple video files
- `convert_video_format` - Change video file formats
- `extract_audio` - Extract audio from video files
- `add_audio_to_video` - Combine audio and video streams
- `create_gif` - Convert video segments to animated GIFs
- `resize_video` - Change video resolution and aspect ratio

**Supported Formats:**
- **Audio:** WAV, MP3, AAC, FLAC, OGG
- **Video:** MP4, AVI, MOV, WebM, MKV
- **Images:** PNG, JPEG, GIF, WebP

**Processing Capabilities:**
- FFmpeg-based processing pipeline
- Batch operations support
- Quality and compression controls
- Metadata preservation and editing

## Server Health and Monitoring

### Health Check Methods

All servers implement standardized health checking:

```yaml
health_check_method: "tools/list"
```

**Health Check Process:**
1. Command existence verification (`which <command>`)
2. STDIO connection establishment
3. MCP initialization handshake
4. Tools list retrieval
5. Capability verification

### Server Status Monitoring

**Real-time Metrics:**
- Server availability (online/offline)
- Response time measurements
- Tool count and capabilities
- Last successful health check timestamp
- Error messages and failure reasons

**Monitoring Configuration:**
```yaml
global_settings:
  health_check_interval: 30  # seconds
  connection_retry_attempts: 3
  connection_retry_delay: 2   # seconds
  auto_reconnect: true
```

### Fallback and Recovery

**Server Priority Levels:**
- **High Priority:** imagen, veo, gemini (core creative functions)
- **Medium Priority:** lyria, chirp3, avtool (enhancement functions)

**Fallback Strategies:**
1. **Capability-based routing** - Route to alternative servers with same capability
2. **Graceful degradation** - Disable unavailable features in UI
3. **Automatic retry** - Retry failed operations with exponential backoff
4. **User notification** - Inform users of temporary service limitations

## Integration Patterns

### Tool Chaining Workflows

**Example Multi-step Workflow:**
```
1. User Request: "Create a video about a sunset with background music"
2. Imagen: Generate sunset image
3. Veo: Create video from image
4. Lyria: Generate ambient music
5. AVTool: Combine video and audio
6. Result: Complete video with soundtrack
```

**Workflow Orchestration:**
- ADK agent analyzes user intent
- Determines required capabilities and tool sequence
- Executes tools in optimal order
- Handles intermediate file passing
- Provides progress updates to user

### Error Handling Integration

**Server-Level Errors:**
- Connection timeouts
- Tool execution failures
- Invalid parameter errors
- Resource exhaustion

**Recovery Mechanisms:**
- Automatic server failover
- Parameter validation and correction
- User-friendly error messages
- Workflow state preservation

### Performance Optimization

**Connection Management:**
- Connection pooling for frequently used servers
- Keep-alive mechanisms for active sessions
- Lazy loading of server connections
- Resource cleanup on idle timeout

**Caching Strategies:**
- Server capability caching
- Tool metadata caching
- Generated content caching (when appropriate)
- Health status caching with TTL

## Development and Testing

### Server Development Guidelines

**Adding New MCP Servers:**
1. Implement MCP protocol compliance
2. Add server configuration to `mcp_servers.yaml`
3. Update capability mappings
4. Add health check implementation
5. Update documentation and tool descriptions

**Testing Requirements:**
- Unit tests for individual tools
- Integration tests with ADK agent
- Health check validation
- Error condition testing
- Performance benchmarking

### Debugging and Troubleshooting

**Common Issues:**
- Server binary not in PATH
- Environment variable misconfiguration
- Network connectivity problems
- Resource limitations (memory, CPU)
- API quota exhaustion

**Debugging Tools:**
- Server status dashboard in Streamlit UI
- Detailed logging with configurable levels
- Arize tracing for request flow analysis
- Health check diagnostics
- Connection state monitoring
