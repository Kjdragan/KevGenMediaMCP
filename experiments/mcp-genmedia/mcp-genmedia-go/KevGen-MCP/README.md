# KevGen-MCP: AI Creative Studio

A sophisticated multimedia generation platform built with Google's ADK (Agent Development Kit) and Streamlit, orchestrating multiple MCP (Model Context Protocol) servers for comprehensive creative workflows.

## 🎯 Overview

KevGen-MCP is a standalone application that dynamically integrates with available MCP servers to provide:

- **Image Generation** (Imagen 3/4)
- **Video Creation** (Veo)
- **Music Composition** (Lyria)
- **Voice Synthesis** (Chirp3-HD)
- **Audio/Video Editing** (AVTool)
- **Multimodal AI Assistance** (Gemini)

## ✨ Key Features

- **Dynamic Server Discovery**: Automatically detects available MCP servers
- **Intelligent Orchestration**: Chains multiple AI services for complex workflows
- **Modern Chat Interface**: Intuitive Streamlit-based UI with multimedia support
- **Production Ready**: Comprehensive error handling, monitoring, and scalability
- **Flexible Deployment**: Works with 1-6 available MCP servers

## 🚀 Quick Start

### Prerequisites

- Python 3.9+
- Google Cloud Project with Vertex AI APIs enabled
- Available MCP servers (at least one from the supported list)
- Required environment variables configured

### Installation

1. **Clone and navigate**:
   ```bash
   cd KevGen-MCP
   ```

2. **Set up virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure environment**:
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Run the application**:
   ```bash
   streamlit run streamlit_app/app.py
   ```

## 🔧 Configuration

### Environment Variables

Create a `.env` file based on `.env.example`:

```bash
# Google Cloud Configuration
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
```

### MCP Server Configuration

Edit `config/mcp_servers.yaml` to specify available MCP servers:

```yaml
servers:
  imagen:
    command: "mcp-imagen-go"
    timeout: 120
    capabilities: ["image_generation", "image_editing"]
    
  veo:
    command: "mcp-veo-go"
    timeout: 300
    capabilities: ["text_to_video", "image_to_video"]
    
  # ... additional servers
```

## 🏗️ Architecture

### Components

- **ADK Agent Core**: Orchestrates MCP servers using Google's ADK framework
- **MCP Integration Layer**: Dynamic server discovery and connection management
- **Streamlit UI**: Modern chat interface with multimedia support
- **Media Handler**: File processing and format management

### Data Flow

```
User Input → Streamlit UI → ADK Agent → MCP Servers → Generated Content → UI Display
```

## 📖 Usage Examples

### Image Generation
```
"Create a futuristic cityscape at sunset with flying cars"
```

### Multi-step Workflow
```
"Generate an image of a cat, then create a short video of it walking, and add background music"
```

### Audio/Video Editing
```
"Convert this video to GIF and add a voiceover saying 'Hello World'"
```

## 🧪 Development

### Project Structure

```
KevGen-MCP/
├── adk_agent/          # ADK agent implementation
├── mcp_integration/    # MCP server integration
├── streamlit_app/      # Streamlit UI components
├── media_handler/      # Media processing utilities
├── config/            # Configuration files
├── docs/              # Project documentation
└── tests/             # Test suites
```

### Running Tests

```bash
pytest tests/
```

### Code Formatting

```bash
black .
isort .
```

## 🔍 Monitoring & Debugging

### Health Checks

The application provides real-time health monitoring for all MCP servers:

- Server availability status
- Response time monitoring
- Error rate tracking
- Connection health

### Logging

Comprehensive logging is available at multiple levels:

```bash
export LOG_LEVEL=DEBUG  # For detailed debugging
export LOG_LEVEL=INFO   # For general information
export LOG_LEVEL=ERROR  # For errors only
```

## 🚢 Deployment

### Docker Deployment

```bash
docker build -t kevgen-mcp .
docker run -p 8501:8501 --env-file .env kevgen-mcp
```

### Cloud Run Deployment

```bash
gcloud run deploy kevgen-mcp \
    --source . \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📝 Documentation

- [Implementation Plan](docs/plan.md) - Detailed development plan
- [Project Status](docs/status.md) - Current progress and lessons learned
- [Setup Guide](docs/setup_guide.md) - Detailed installation instructions
- [User Guide](docs/user_guide.md) - End-user documentation

## ⚠️ Troubleshooting

### Common Issues

1. **MCP Server Not Found**
   - Ensure MCP server binaries are in PATH
   - Check `config/mcp_servers.yaml` configuration
   - Verify environment variables

2. **Connection Timeouts**
   - Increase timeout values in configuration
   - Check network connectivity
   - Monitor server resource usage

3. **Memory Issues**
   - Reduce concurrent operations
   - Clear media cache regularly
   - Monitor file sizes

## 📄 License

This project is part of the Vertex AI Creative Studio experiments and follows the same licensing terms.

## 🙏 Acknowledgments

Built with:
- [Google ADK](https://github.com/google/adk-python) - Agent Development Kit
- [Streamlit](https://streamlit.io) - Web application framework
- [MCP](https://modelcontextprotocol.io) - Model Context Protocol

---

**Current Status**: Phase 1 - Foundation Setup Complete  
**Last Updated**: 2025-08-29