# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Architecture

This repository contains Go implementations of Model Context Protocol (MCP) servers for Google Cloud's generative media APIs. The project uses a Go workspace architecture with the following key components:

- **`mcp-common`**: Shared package providing configuration, file utilities, GCS utilities, model configuration management, and OpenTelemetry setup
- **Individual MCP servers**: Each in its own directory (`mcp-*-go`), implementing specific generative AI capabilities:
  - `mcp-imagen-go`: Image generation using Imagen models
  - `mcp-veo-go`: Video generation using Veo models  
  - `mcp-lyria-go`: Music generation using Lyria models
  - `mcp-gemini-go`: Multimodal text/image generation using Gemini
  - `mcp-chirp3-go`: Text-to-speech using Chirp3-HD voices
  - `mcp-avtool-go`: Audio/video manipulation using ffmpeg

All servers follow a consistent architecture using the `github.com/mark3labs/mcp-go` library and support stdio, HTTP, and SSE transport protocols.

## Essential Commands

### Installation and Setup
```bash
# Easy installation (recommended)
./install.sh

# Manual installation 
go work sync
go install ./mcp-avtool-go ./mcp-chirp3-go ./mcp-gemini-go ./mcp-imagen-go ./mcp-lyria-go ./mcp-veo-go

# Verify installation
ls $(go env GOBIN)/mcp-*
```

### Building Individual Servers
```bash
# Navigate to specific server directory, then:
go build

# Example for imagen server:
cd mcp-imagen-go && go build
```

### Testing
```bash
# Run unit tests for mcp-common
cd mcp-common && go test

# Basic server verification (example with imagen)
cd mcp-imagen-go && ./verify.sh

# Test MCP communication
echo '{"jsonrpc":"2.0","method":"tools/list","id":1}' | mcp-imagen-go | jq .
```

### Development Workflow
```bash
# Sync workspace dependencies before making changes
go work sync

# Build and test changes in a specific server
cd mcp-imagen-go
go build
./verify.sh

# Test prompts functionality
export PROJECT_ID=$(gcloud config get project)
echo '{"jsonrpc":"2.0","method":"prompts/list","id":1}' | ./mcp-imagen-go | jq .
```

## Required Environment Variables

All servers require:
- `PROJECT_ID`: Google Cloud Project ID (required - servers will terminate without this)
- `LOCATION`: Google Cloud region (defaults to `us-central1`)
- `GENMEDIA_BUCKET`: Default GCS bucket for outputs (optional)
- `PORT`: HTTP server port (defaults to `8080`)

For local development with OpenTelemetry:
- `OTEL_EXPORTER_OTLP_INSECURE=true`: Use insecure OTLP connection
- `OTEL_EXPORTER_OTLP_ENDPOINT`: OTel collector endpoint (defaults to `localhost:4317`)

## Model Configuration System

The `mcp-common/models.go` file contains centralized model configuration. When working with model-specific features:

1. Define model constraints in the appropriate `Supported*Models` map
2. Use `Build*ModelDescription` functions for tool parameter descriptions
3. Use `Resolve*Model` functions to get canonical model names from user input
4. Apply model-specific constraints in tool handlers

## Adding New MCP Servers

1. Create new directory following `mcp-*-go` naming convention
2. Initialize with `go mod init` and add to `go.work` file
3. Import and use `mcp-common` package for shared functionality
4. Follow existing server patterns for transport protocol support
5. Add installation commands to root-level scripts

## File and GCS Utilities

The `mcp-common` package provides utilities for handling both local files and GCS URIs:
- `PrepareInputFile`: Handles local files or downloads from GCS
- `HandleOutputPreparation`: Creates temporary output files  
- `ProcessOutputAfterFFmpeg`: Moves outputs to final destinations
- GCS path parsing and upload/download utilities

All servers support mixed local/GCS file operations through these utilities.