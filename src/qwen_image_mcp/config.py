# src/qwen_image_mcp/config.py
"""Configuration management using Pydantic Settings."""

from pathlib import Path
from typing import Optional
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # General settings
    app_name: str = "Qwen Image MCP"
    debug: bool = Field(False, description="Enable debug mode")
    log_level: str = Field("INFO", description="Logging level")
    
    # Paths
    project_root: Path = Field(
        default_factory=lambda: Path(__file__).parent.parent.parent,
        description="Project root directory"
    )
    data_dir: Path = Field(default=None, description="Data directory path")
    
    @field_validator("data_dir", mode="before")
    def set_data_dir(cls, v, values):
        if v is None:
            return values.data.get("project_root") / "data"
        return Path(v)
    
