"""
ADK Agent Configuration Management

This module provides configuration management for the KevGen-MCP ADK agent,
including environment variable loading, server discovery settings, and
runtime configuration validation.
"""

import os
from pathlib import Path
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
from dotenv import load_dotenv
import yaml
from loguru import logger


@dataclass
class MCPServerConfig:
    """Configuration for a single MCP server."""
    
    name: str
    command: str
    transport: str = "stdio"
    timeout: int = 120
    capabilities: List[str] = field(default_factory=list)
    description: str = ""
    priority: str = "medium"
    health_check_method: str = "tools/list"
    enabled: bool = True
    args: List[str] = field(default_factory=list)
    env: Dict[str, str] = field(default_factory=dict)


@dataclass
class GlobalServerSettings:
    """Global settings for MCP server management."""
    
    max_concurrent_connections: int = 3
    connection_retry_attempts: int = 3
    connection_retry_delay: int = 2
    health_check_interval: int = 30
    auto_reconnect: bool = True
    log_server_communication: bool = False


@dataclass
class ADKAgentConfig:
    """Main configuration class for the ADK agent."""
    
    # Google Cloud Configuration
    project_id: str = ""
    location: str = "us-central1"
    genmedia_bucket: str = ""
    
    # ADK Configuration
    google_genai_use_vertexai: bool = True
    gemini_api_key: Optional[str] = None
    
    # Application Configuration
    streamlit_server_port: int = 8501
    debug_mode: bool = False
    log_level: str = "INFO"
    
    # MCP Server Configuration
    mcp_server_timeout: int = 300
    mcp_discover_retry_attempts: int = 3
    mcp_health_check_interval: int = 30
    
    # Media Configuration
    max_file_size_mb: int = 100
    supported_image_formats: List[str] = field(default_factory=lambda: ["jpg", "jpeg", "png", "gif", "webp"])
    supported_video_formats: List[str] = field(default_factory=lambda: ["mp4", "mov", "avi", "mkv"])
    supported_audio_formats: List[str] = field(default_factory=lambda: ["mp3", "wav", "flac", "aac"])
    
    # Security Configuration
    enable_content_filtering: bool = True
    max_concurrent_generations: int = 5
    rate_limit_per_hour: int = 100
    
    # MCP Server Configuration
    servers: Dict[str, MCPServerConfig] = field(default_factory=dict)
    global_server_settings: GlobalServerSettings = field(default_factory=GlobalServerSettings)
    
    # Runtime Configuration
    config_dir: Path = field(default_factory=lambda: Path.cwd() / "config")
    
    @classmethod
    def load_from_env(cls, env_file: Optional[str] = None) -> "ADKAgentConfig":
        """
        Load configuration from environment variables and optional .env file.
        
        Args:
            env_file: Path to .env file to load. If None, looks for .env in current directory.
            
        Returns:
            Configured ADKAgentConfig instance.
        """
        # Load environment variables from .env file if it exists
        if env_file:
            load_dotenv(env_file)
        else:
            # Look for .env file in current directory
            env_path = Path.cwd() / ".env"
            if env_path.exists():
                load_dotenv(env_path)
        
        config = cls()
        
        # Google Cloud Configuration
        config.project_id = os.getenv("PROJECT_ID", "")
        config.location = os.getenv("LOCATION", "us-central1")
        config.genmedia_bucket = os.getenv("GENMEDIA_BUCKET", "")
        
        # ADK Configuration
        config.google_genai_use_vertexai = os.getenv("GOOGLE_GENAI_USE_VERTEXAI", "True").lower() == "true"
        config.gemini_api_key = os.getenv("GEMINI_API_KEY")
        
        # Application Configuration
        config.streamlit_server_port = int(os.getenv("STREAMLIT_SERVER_PORT", "8501"))
        config.debug_mode = os.getenv("DEBUG_MODE", "false").lower() == "true"
        config.log_level = os.getenv("LOG_LEVEL", "INFO").upper()
        
        # MCP Server Configuration
        config.mcp_server_timeout = int(os.getenv("MCP_SERVER_TIMEOUT", "300"))
        config.mcp_discover_retry_attempts = int(os.getenv("MCP_DISCOVER_RETRY_ATTEMPTS", "3"))
        config.mcp_health_check_interval = int(os.getenv("MCP_HEALTH_CHECK_INTERVAL", "30"))
        
        # Media Configuration
        config.max_file_size_mb = int(os.getenv("MAX_FILE_SIZE_MB", "100"))
        
        image_formats = os.getenv("SUPPORTED_IMAGE_FORMATS", "jpg,jpeg,png,gif,webp")
        config.supported_image_formats = [fmt.strip() for fmt in image_formats.split(",")]
        
        video_formats = os.getenv("SUPPORTED_VIDEO_FORMATS", "mp4,mov,avi,mkv")
        config.supported_video_formats = [fmt.strip() for fmt in video_formats.split(",")]
        
        audio_formats = os.getenv("SUPPORTED_AUDIO_FORMATS", "mp3,wav,flac,aac")
        config.supported_audio_formats = [fmt.strip() for fmt in audio_formats.split(",")]
        
        # Security Configuration
        config.enable_content_filtering = os.getenv("ENABLE_CONTENT_FILTERING", "true").lower() == "true"
        config.max_concurrent_generations = int(os.getenv("MAX_CONCURRENT_GENERATIONS", "5"))
        config.rate_limit_per_hour = int(os.getenv("RATE_LIMIT_PER_HOUR", "100"))
        
        return config
    
    def load_mcp_servers_config(self, config_file: Optional[Path] = None) -> None:
        """
        Load MCP server configuration from YAML file.
        
        Args:
            config_file: Path to MCP servers configuration file.
                        If None, uses config/mcp_servers.yaml
        """
        if config_file is None:
            config_file = self.config_dir / "mcp_servers.yaml"
        
        if not config_file.exists():
            logger.warning(f"MCP servers config file not found: {config_file}")
            return
        
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config_data = yaml.safe_load(f)
            
            if not config_data:
                logger.warning(f"Empty or invalid MCP servers config file: {config_file}")
                return
            
            # Load server configurations
            servers_config = config_data.get("servers", {})
            for server_name, server_data in servers_config.items():
                self.servers[server_name] = MCPServerConfig(
                    name=server_name,
                    command=server_data.get("command", ""),
                    transport=server_data.get("transport", "stdio"),
                    timeout=server_data.get("timeout", 120),
                    capabilities=server_data.get("capabilities", []),
                    description=server_data.get("description", ""),
                    priority=server_data.get("priority", "medium"),
                    health_check_method=server_data.get("health_check_method", "tools/list"),
                    enabled=server_data.get("enabled", True),
                    args=server_data.get("args", []),
                    env=server_data.get("env", {})
                )
            
            # Load global server settings
            global_settings = config_data.get("global_settings", {})
            self.global_server_settings = GlobalServerSettings(
                max_concurrent_connections=global_settings.get("max_concurrent_connections", 3),
                connection_retry_attempts=global_settings.get("connection_retry_attempts", 3),
                connection_retry_delay=global_settings.get("connection_retry_delay", 2),
                health_check_interval=global_settings.get("health_check_interval", 30),
                auto_reconnect=global_settings.get("auto_reconnect", True),
                log_server_communication=global_settings.get("log_server_communication", False)
            )
            
            logger.info(f"Loaded configuration for {len(self.servers)} MCP servers from {config_file}")
            
        except Exception as e:
            logger.error(f"Failed to load MCP servers config from {config_file}: {e}")
            raise
    
    def get_enabled_servers(self) -> Dict[str, MCPServerConfig]:
        """
        Get all enabled MCP server configurations.
        
        Returns:
            Dictionary of enabled server configurations keyed by server name.
        """
        return {name: config for name, config in self.servers.items() if config.enabled}
    
    def get_servers_by_capability(self, capability: str) -> Dict[str, MCPServerConfig]:
        """
        Get all enabled servers that support a specific capability.
        
        Args:
            capability: The capability to filter by.
            
        Returns:
            Dictionary of server configurations that support the capability.
        """
        return {
            name: config 
            for name, config in self.get_enabled_servers().items() 
            if capability in config.capabilities
        }
    
    def get_high_priority_servers(self) -> Dict[str, MCPServerConfig]:
        """
        Get all enabled high-priority servers.
        
        Returns:
            Dictionary of high-priority server configurations.
        """
        return {
            name: config 
            for name, config in self.get_enabled_servers().items() 
            if config.priority == "high"
        }
    
    def validate(self) -> List[str]:
        """
        Validate the configuration and return any validation errors.
        
        Returns:
            List of validation error messages. Empty if configuration is valid.
        """
        errors = []
        
        # Validate required Google Cloud settings
        if not self.project_id:
            errors.append("PROJECT_ID is required but not set")
        
        if not self.genmedia_bucket:
            errors.append("GENMEDIA_BUCKET is required but not set")
        
        # Validate MCP server configurations
        if not self.servers:
            errors.append("No MCP servers configured")
        
        enabled_servers = self.get_enabled_servers()
        if not enabled_servers:
            errors.append("No MCP servers are enabled")
        
        # Validate server commands
        for name, server in enabled_servers.items():
            if not server.command:
                errors.append(f"Server '{name}' has no command specified")
            
            if server.timeout <= 0:
                errors.append(f"Server '{name}' has invalid timeout: {server.timeout}")
        
        # Validate media settings
        if self.max_file_size_mb <= 0:
            errors.append(f"Invalid max_file_size_mb: {self.max_file_size_mb}")
        
        # Validate security settings
        if self.max_concurrent_generations <= 0:
            errors.append(f"Invalid max_concurrent_generations: {self.max_concurrent_generations}")
        
        if self.rate_limit_per_hour <= 0:
            errors.append(f"Invalid rate_limit_per_hour: {self.rate_limit_per_hour}")
        
        return errors
    
    def setup_logging(self) -> None:
        """Configure logging based on the configuration."""
        logger.remove()  # Remove default handler
        
        log_format = "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>"
        
        logger.add(
            sink=lambda msg: print(msg, end=''),
            format=log_format,
            level=self.log_level,
            colorize=True
        )
        
        if self.debug_mode:
            # Add debug-level file logging in debug mode
            logger.add(
                "logs/kevgen_adk_agent.log",
                format=log_format,
                level="DEBUG",
                rotation="1 day",
                retention="7 days"
            )
        
        logger.info(f"Logging configured with level: {self.log_level}")