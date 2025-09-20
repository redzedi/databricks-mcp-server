"""
Configuration settings for the Databricks MCP server.
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional
from datetime import datetime, timezone

# Import dotenv if available, but don't require it
try:
    from dotenv import load_dotenv
    # Load .env file if it exists
    load_dotenv()
    print("Successfully loaded dotenv")
except ImportError:
    print("WARNING: python-dotenv not found, environment variables must be set manually")
    # We'll just rely on OS environment variables being set manually

from pydantic import field_validator
from pydantic_settings import BaseSettings

# Version
VERSION = "0.1.0"


def get_databricks_cli_config() -> Dict[str, Any]:
    """
    Read Databricks CLI configuration from ~/.databrickscfg.
    
    Returns:
        Dictionary containing the configuration for the DEFAULT profile
    """
    config_path = Path.home() / ".databrickscfg"
    
    if not config_path.exists():
        return {}
    
    config = {}
    current_section = None
    
    try:
        with open(config_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line.startswith('[') and line.endswith(']'):
                    current_section = line[1:-1]
                elif '=' in line and current_section == 'DEFAULT':
                    key, value = line.split('=', 1)
                    config[key.strip()] = value.strip()
    except Exception as e:
        print(f"Warning: Could not read Databricks CLI config: {e}")
        return {}
    
    return config


def get_databricks_cli_token(host: str) -> Optional[str]:
    """
    Get access token from Databricks CLI token cache.
    
    Args:
        host: The Databricks host URL
        
    Returns:
        Access token if available and not expired, None otherwise
    """
    token_cache_path = Path.home() / ".databricks" / "token-cache.json"
    
    if not token_cache_path.exists():
        return None
    
    try:
        with open(token_cache_path, 'r') as f:
            cache_data = json.load(f)
        
        tokens = cache_data.get('tokens', {})
        token_info = tokens.get(host)
        
        if not token_info:
            return None
        
        # Check if token is expired
        expiry_str = token_info.get('expiry')
        if expiry_str:
            try:
                expiry = datetime.fromisoformat(expiry_str.replace('Z', '+00:00'))
                if datetime.now(timezone.utc) >= expiry:
                    print(f"Token for {host} has expired")
                    return None
            except ValueError:
                print(f"Could not parse expiry date: {expiry_str}")
                return None
        
        return token_info.get('access_token')
        
    except Exception as e:
        print(f"Warning: Could not read Databricks CLI token cache: {e}")
        return None


def get_databricks_credentials() -> tuple[str, str]:
    """
    Get Databricks host and token from various sources in order of preference:
    1. Environment variables (DATABRICKS_HOST, DATABRICKS_TOKEN)
    2. Databricks CLI configuration and token cache
    
    Returns:
        Tuple of (host, token)
    """
    # First, try environment variables
    env_host = os.environ.get("DATABRICKS_HOST")
    env_token = os.environ.get("DATABRICKS_TOKEN")
    
    if env_host and env_token:
        print("Using Databricks credentials from environment variables")
        return env_host, env_token
    
    # Try Databricks CLI configuration
    cli_config = get_databricks_cli_config()
    cli_host = cli_config.get('host')
    
    if cli_host:
        cli_token = get_databricks_cli_token(cli_host)
        if cli_token:
            print(f"Using Databricks credentials from CLI configuration (host: {cli_host})")
            return cli_host, cli_token
        else:
            print(f"Found CLI config for {cli_host} but no valid token")
    
    # Fallback to defaults
    print("Using default Databricks credentials (please set environment variables or configure CLI)")
    return "https://example.databricks.net", "dapi_token_placeholder"


class Settings(BaseSettings):
    """Base settings for the application."""

    # Databricks API configuration - will be set dynamically
    DATABRICKS_HOST: str = "https://example.databricks.net"
    DATABRICKS_TOKEN: str = "dapi_token_placeholder"

    # Server configuration
    SERVER_HOST: str = os.environ.get("SERVER_HOST", "0.0.0.0") 
    SERVER_PORT: int = int(os.environ.get("SERVER_PORT", "8000"))
    DEBUG: bool = os.environ.get("DEBUG", "False").lower() == "true"

    # Logging
    LOG_LEVEL: str = os.environ.get("LOG_LEVEL", "INFO")
    
    # Version
    VERSION: str = VERSION

    @field_validator("DATABRICKS_HOST")
    def validate_databricks_host(cls, v: str) -> str:
        """Validate Databricks host URL."""
        if not v.startswith(("https://", "http://")):
            raise ValueError("DATABRICKS_HOST must start with http:// or https://")
        return v

    class Config:
        """Pydantic configuration."""

        env_file = ".env"
        case_sensitive = True


# Create global settings instance
settings = Settings()

# Initialize Databricks credentials from CLI or environment
host, token = get_databricks_credentials()
settings.DATABRICKS_HOST = host
settings.DATABRICKS_TOKEN = token


def get_api_headers() -> Dict[str, str]:
    """Get headers for Databricks API requests."""
    return {
        "Authorization": f"Bearer {settings.DATABRICKS_TOKEN}",
        "Content-Type": "application/json",
    }


def get_databricks_api_url(endpoint: str) -> str:
    """
    Construct the full Databricks API URL.
    
    Args:
        endpoint: The API endpoint path, e.g., "/api/2.0/clusters/list"
    
    Returns:
        Full URL to the Databricks API endpoint
    """
    # Ensure endpoint starts with a slash
    if not endpoint.startswith("/"):
        endpoint = f"/{endpoint}"

    # Remove trailing slash from host if present
    host = settings.DATABRICKS_HOST.rstrip("/")
    
    return f"{host}{endpoint}" 