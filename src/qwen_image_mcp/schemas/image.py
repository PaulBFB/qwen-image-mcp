# src/qwen_image_mcp/schemas/image.py
"""Pydantic models for image generation requests and responses."""

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator


class ImageGenerationRequest(BaseModel):
    """Request schema for image generation."""

    prompt: str = Field(
        ..., description="Text prompt for image generation", min_length=1
    )
    negative_prompt: str | None = Field(
        None, description="Negative prompt describing what to avoid"
    )
    aspect_ratio: str = Field(
        "16:9", description="Aspect ratio: '1:1', '16:9', '9:16', '4:3', '3:4'"
    )
    inference_steps: int = Field(
        50, description="Number of inference steps (20-100)", ge=20, le=100
    )
    cfg_scale: float = Field(
        4.0, description="CFG scale for prompt adherence (3.0-7.0)", ge=3.0, le=7.0
    )
    seed: int | None = Field(None, description="Random seed for reproducibility")
    quality_prompt_lang: Literal["en", "zh"] = Field(
        "en", description="Language for quality enhancement"
    )

    @field_validator("aspect_ratio")
    @classmethod
    def validate_aspect_ratio(cls, v: str) -> str:
        valid_ratios = {"1:1", "16:9", "9:16", "4:3", "3:4"}
        if v not in valid_ratios:
            raise ValueError(f"Aspect ratio must be one of: {', '.join(valid_ratios)}")
        return v


class ImageGenerationResponse(BaseModel):
    """Response schema for image generation."""

    success: bool = Field(..., description="Whether generation was successful")
    image_path: str | None = Field(None, description="Path to generated image file")
    filename: str | None = Field(None, description="Generated image filename")
    prompt_used: str | None = Field(
        None, description="Full prompt used including quality enhancement"
    )
    parameters: dict[str, Any] | None = Field(
        None, description="Generation parameters used"
    )
    generation_time: float | None = Field(
        None, description="Time taken to generate image in seconds"
    )
    timestamp: datetime = Field(
        default_factory=datetime.now, description="Generation timestamp"
    )
    error_message: str | None = Field(
        None, description="Error message if generation failed"
    )


class ImageMetadata(BaseModel):
    """Metadata for generated images."""

    prompt: str
    negative_prompt: str | None
    width: int
    height: int
    inference_steps: int
    cfg_scale: float
    seed: int | None
    model_name: str
    device: str
    torch_dtype: str
    generation_time: float
    timestamp: datetime
