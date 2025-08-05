# src/qwen_image_mcp/config.py
"""Configuration management using Pydantic Settings."""

from pathlib import Path
from typing import Any

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with environment variable support."""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", case_sensitive=False, extra="ignore"
    )

    # General settings
    app_name: str = "Qwen Image MCP"
    debug: bool = Field(False, description="Enable debug mode")
    log_level: str = Field("INFO", description="Logging level")

    # Paths
    project_root: Path = Field(
        default_factory=lambda: Path(__file__).parent.parent.parent,
        description="Project root directory",
    )
    data_dir: Path | None = Field(default=None, description="Data directory path")
    output_dir: Path | None = Field(
        default=None, description="Output directory for generated images"
    )

    # Qwen-Image Model Configuration
    model_name: str = Field("Qwen/Qwen-Image", description="Hugging Face model name")
    device: str = Field("auto", description="Device to use: 'auto', 'cuda', 'cpu'")
    torch_dtype: str = Field(
        "auto", description="Torch data type: 'auto', 'float32', 'bfloat16'"
    )

    # Image Generation Defaults
    default_width: int = Field(1664, description="Default image width")
    default_height: int = Field(928, description="Default image height")
    default_inference_steps: int = Field(
        50, description="Default number of inference steps"
    )
    default_cfg_scale: float = Field(4.0, description="Default CFG scale")
    default_seed: int | None = Field(None, description="Default random seed")

    # Quality Enhancement Prompts
    quality_prompts: dict[str, str] = Field(
        default={
            "en": "Ultra HD, 4K, cinematic composition.",
            "zh": "超清, 4K, 电影级构图",
        },
        description="Quality enhancement prompts by language",
    )

    # Predefined Aspect Ratios
    aspect_ratios: dict[str, tuple[int, int]] = Field(
        default={
            "1:1": (1328, 1328),  # Square
            "16:9": (1664, 928),  # Widescreen
            "9:16": (928, 1664),  # Portrait/Mobile
            "4:3": (1472, 1140),  # Standard
            "3:4": (1140, 1472),  # Portrait standard
        },
        description="Predefined aspect ratios with dimensions",
    )

    @field_validator("data_dir", mode="before")
    @classmethod
    def set_data_dir(cls, v: Any, values: Any) -> Path:
        if v is None:
            project_root = values.data.get("project_root")
            if isinstance(project_root, Path):
                return project_root / "data"
            else:
                return Path(__file__).parent.parent.parent / "data"
        return Path(v)

    @field_validator("output_dir", mode="before")
    @classmethod
    def set_output_dir(cls, v: Any, values: Any) -> Path:
        if v is None:
            project_root = values.data.get("project_root")
            if isinstance(project_root, Path):
                return project_root / "outputs"
            else:
                return Path(__file__).parent.parent.parent / "outputs"
        return Path(v)
