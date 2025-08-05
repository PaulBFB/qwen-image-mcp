# src/qwen_image_mcp/server.py
"""Qwen Image MCP Server - Main server implementation."""

import sys
from typing import Any, Literal

from fastmcp import FastMCP
from loguru import logger

from qwen_image_mcp.config import Settings
from qwen_image_mcp.image_service import QwenImageService
from qwen_image_mcp.schemas.image import ImageGenerationRequest, ImageGenerationResponse

# Initialize settings and service
settings = Settings()
image_service = QwenImageService(settings)

# Create MCP server
mcp = FastMCP("Qwen Image Generator")

# Configure logging
logger.remove()  # Remove default handler
logger.add(
    sys.stderr,
    level=settings.log_level,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
)

logger.info(f"Starting Qwen Image MCP Server v{settings.app_name}")
logger.info(f"Output directory: {settings.output_dir}")
logger.info(f"Model: {settings.model_name}")


@mcp.tool
async def generate_image(
    prompt: str,
    negative_prompt: str | None = None,
    aspect_ratio: str = "16:9",
    inference_steps: int = 50,
    cfg_scale: float = 4.0,
    seed: int | None = None,
    quality_prompt_lang: Literal["en", "zh"] = "en",
) -> dict[str, Any]:
    """Generate an image using Qwen-Image model.

    Args:
        prompt: Text description of the image to generate
        negative_prompt: Description of what to avoid in the image
        aspect_ratio: Image aspect ratio ('1:1', '16:9', '9:16', '4:3', '3:4')
        inference_steps: Number of denoising steps (20-100, higher = better quality)
        cfg_scale: Guidance scale for prompt adherence (3.0-7.0, higher = more adherence)
        seed: Random seed for reproducible results
        quality_prompt_lang: Language for quality enhancement ('en' or 'zh')

    Returns:
        dict: Generation result with image path and metadata
    """
    logger.info(f"Received image generation request: {prompt[:100]}...")

    try:
        # Validate quality_prompt_lang
        if quality_prompt_lang not in ("en", "zh"):
            quality_prompt_lang = "en"

        # Create request object with validation
        request = ImageGenerationRequest(
            prompt=prompt,
            negative_prompt=negative_prompt,
            aspect_ratio=aspect_ratio,
            inference_steps=inference_steps,
            cfg_scale=cfg_scale,
            seed=seed,
            quality_prompt_lang=quality_prompt_lang,
        )

        # Generate image
        response = await image_service.generate_image(request)

        # Return response as dict for MCP
        return response.model_dump()

    except Exception as e:
        error_msg = f"Failed to generate image: {e!s}"
        logger.error(error_msg)
        return {
            "success": False,
            "error_message": error_msg,
            "timestamp": ImageGenerationResponse(
                success=False,
                image_path=None,
                filename=None,
                prompt_used=None,
                parameters=None,
                generation_time=None,
                error_message=error_msg,
            ).timestamp.isoformat(),
        }


@mcp.resource("config://settings")
def get_server_config() -> dict[str, Any]:
    """Get server configuration and status."""
    return {
        "app_name": settings.app_name,
        "model_name": settings.model_name,
        "device": image_service.device or "not_initialized",
        "torch_dtype": str(image_service.torch_dtype)
        if image_service.torch_dtype
        else "not_initialized",
        "output_dir": str(settings.output_dir),
        "supported_aspect_ratios": list(settings.aspect_ratios.keys()),
        "default_inference_steps": settings.default_inference_steps,
        "default_cfg_scale": settings.default_cfg_scale,
        "quality_languages": list(settings.quality_prompts.keys()),
    }


@mcp.resource("help://usage")
def get_usage_help() -> str:
    """Get usage help and examples."""
    return """
# Qwen Image Generator Usage

## Basic Usage
Use the `generate_image` tool with a text prompt:

```
generate_image("A serene mountain landscape with a crystal clear lake")
```

## Advanced Usage
Customize generation parameters:

```
generate_image(
    prompt="A futuristic city at sunset",
    aspect_ratio="16:9",
    inference_steps=75,
    cfg_scale=5.0,
    seed=42
)
```

## Aspect Ratios
- `1:1` - Square (1328x1328)
- `16:9` - Widescreen (1664x928)
- `9:16` - Portrait/Mobile (928x1664)
- `4:3` - Standard (1472x1140)
- `3:4` - Portrait Standard (1140x1472)

## Parameters
- `inference_steps`: 20-100 (higher = better quality, slower)
- `cfg_scale`: 3.0-7.0 (higher = more prompt adherence)
- `quality_prompt_lang`: "en" or "zh" for language-specific enhancement
- `seed`: Integer for reproducible results

## Text Rendering
Qwen-Image excels at rendering text in images:

```
generate_image("A coffee shop sign reading 'Welcome' in elegant script")
```
"""


def cleanup_handler() -> None:
    """Cleanup handler for graceful shutdown."""
    logger.info("Shutting down Qwen Image MCP Server...")
    image_service.cleanup()


if __name__ == "__main__":
    try:
        # Register cleanup handler for graceful shutdown
        import atexit

        atexit.register(cleanup_handler)

        logger.info("Qwen Image MCP Server is ready")
        mcp.run()
    except KeyboardInterrupt:
        logger.info("Received interrupt signal")
        cleanup_handler()
        sys.exit(0)
    except Exception as e:
        logger.error(f"Server error: {e}")
        cleanup_handler()
        sys.exit(1)
