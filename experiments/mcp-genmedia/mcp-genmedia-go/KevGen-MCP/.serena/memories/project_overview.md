# KevGen-MCP Project Overview

## Purpose
KevGen-MCP is a sophisticated multimedia generation platform that orchestrates multiple MCP (Model Context Protocol) servers to provide comprehensive creative AI workflows. It serves as a unified interface for generating images, videos, music, voice synthesis, and performing audio/video editing through Google's ADK (Agent Development Kit) framework.

## Core Capabilities
- **Image Generation**: Imagen 3/4 models for high-quality image creation and editing
- **Video Creation**: Veo models for text-to-video and image-to-video generation
- **Music Composition**: Lyria models for original music generation from text prompts
- **Voice Synthesis**: Chirp3-HD for high-quality text-to-speech with multiple voices
- **Audio/Video Editing**: AVTool for comprehensive media manipulation and format conversion
- **Multimodal AI**: Gemini integration for advanced AI assistance and content understanding

## Architecture Philosophy
The project follows a modular, microservices-inspired architecture where each creative capability is provided by an independent MCP server. The ADK agent acts as an intelligent orchestrator that can chain multiple services together for complex creative workflows.

## Key Design Principles
1. **Dynamic Server Discovery**: Automatically detects and integrates available MCP servers
2. **Graceful Degradation**: Functions with 1-6 available servers, adapting capabilities accordingly
3. **Intelligent Orchestration**: Chains multiple AI services for complex multi-step workflows
4. **Production Ready**: Comprehensive error handling, monitoring, and observability
5. **User-Centric Interface**: Modern Streamlit-based chat interface with multimedia support