# KevGen-MCP Setup Guide

## Quick Start

This guide will help you set up and run the KevGen-MCP AI Creative Studio.

### Prerequisites

- Python 3.9 or later
- Google Cloud Project with Vertex AI APIs enabled
- At least one MCP server from the parent project available
- Git

### 1. Environment Setup

```bash
# Navigate to the project directory
cd KevGen-MCP

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
# venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your settings
nano .env  # or your preferred editor
```

Required environment variables:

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

### 3. MCP Server Setup

Ensure the MCP server binaries are in your PATH:

```bash
# Add to your ~/.bashrc or ~/.zshrc
export PATH="$PATH:/home/kjdrag/go/bin"

# Reload shell
source ~/.bashrc
```

Verify MCP servers are available:

```bash
# Test each server
echo '{"jsonrpc":"2.0","method":"tools/list","id":1}' | mcp-imagen-go
echo '{"jsonrpc":"2.0","method":"tools/list","id":1}' | mcp-veo-go
echo '{"jsonrpc":"2.0","method":"tools/list","id":1}' | mcp-lyria-go
```

### 4. Validation

Run the test script to validate your setup:

```bash
python test_app.py
```

Expected output:
```
🚀 KevGen-MCP Phase 1 Validation
==================================================
⚙️ Testing Configuration...
✅ Required environment variables are set
✅ Found configuration file: config/mcp_servers.yaml
...
🎉 All tests passed! Phase 1 implementation is ready.
```

### 5. Run the Application

```bash
streamlit run streamlit_app/app.py
```

The application will be available at http://localhost:8501

## Troubleshooting

### Common Issues

#### 1. "Failed to initialize ADK agent"

**Cause**: Missing or incorrect environment variables.

**Solution**:
- Check your `.env` file has all required variables
- Ensure `PROJECT_ID` is set to your actual Google Cloud project
- Verify `GEMINI_API_KEY` is valid

#### 2. "No MCP servers are currently available"

**Cause**: MCP server binaries not found in PATH.

**Solution**:
- Ensure MCP servers are built and installed:
  ```bash
  cd ../  # Go to parent mcp-genmedia-go directory
  ./install.sh
  ```
- Verify PATH includes Go binary directory:
  ```bash
  echo $PATH | grep go/bin
  ```

#### 3. "Import test failed"

**Cause**: Missing dependencies or Python path issues.

**Solution**:
- Ensure you're in the virtual environment:
  ```bash
  which python  # Should point to venv/bin/python
  ```
- Reinstall dependencies:
  ```bash
  pip install -r requirements.txt --force-reinstall
  ```

#### 4. "Google Cloud authentication failed"

**Cause**: Missing or incorrect Google Cloud credentials.

**Solution**:
- Set up Application Default Credentials:
  ```bash
  gcloud auth application-default login
  ```
- Or set service account key:
  ```bash
  export GOOGLE_APPLICATION_CREDENTIALS="path/to/your/key.json"
  ```

### Advanced Configuration

#### Custom MCP Server Configuration

Edit `config/mcp_servers.yaml` to customize server settings:

```yaml
servers:
  imagen:
    command: "mcp-imagen-go"
    timeout: 120  # Increase for slower systems
    priority: "high"
  # ... other servers
```

#### Development Mode

Enable debug mode for detailed logging:

```bash
# In .env file
DEBUG_MODE=true
LOG_LEVEL=DEBUG
```

#### Port Configuration

Change the default port:

```bash
# In .env file
STREAMLIT_SERVER_PORT=8080
```

Then run with:
```bash
streamlit run streamlit_app/app.py --server.port 8080
```

## Development Setup

### Code Quality Tools

```bash
# Install development dependencies
pip install black isort pytest pytest-asyncio

# Format code
black .
isort .

# Run tests
pytest tests/
```

### Docker Development

```bash
# Build Docker image
docker build -t kevgen-mcp .

# Run container
docker run -p 8501:8501 --env-file .env kevgen-mcp
```

## Production Deployment

### Cloud Run Deployment

```bash
# Build and deploy
gcloud run deploy kevgen-mcp \
    --source . \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated \
    --set-env-vars PROJECT_ID=$PROJECT_ID,GOOGLE_GENAI_USE_VERTEXAI=True
```

### Environment Variables for Production

```bash
# Production .env
DEBUG_MODE=false
LOG_LEVEL=INFO
STREAMLIT_SERVER_PORT=8080
MAX_CONCURRENT_GENERATIONS=3
RATE_LIMIT_PER_HOUR=50
```

## Support

For issues and questions:

1. Check the [troubleshooting section](#troubleshooting) above
2. Review logs in debug mode
3. Validate your setup with `python test_app.py`
4. Check [project status](status.md) for known issues

## Next Steps

Once setup is complete:

1. **Explore the Interface**: Navigate through the different tabs (AI Assistant, Image Studio, etc.)
2. **Test Generation**: Try simple prompts to test your MCP server connections
3. **Upload Files**: Test file upload functionality with reference images
4. **Monitor Status**: Check the sidebar for server status and generation statistics

The application is ready for Phase 2 development and testing!