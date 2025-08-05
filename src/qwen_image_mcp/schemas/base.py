# src/qwen_image_mcp/schemas/base.py
"""Base schemas and common models."""

from pydantic import BaseModel as PydanticBaseModel


class BaseModel(PydanticBaseModel):
    """Base model with common configuration."""

    model_config = {"extra": "forbid", "validate_assignment": True}
