# src/qwen_image_mcp/image_service.py
"""Image generation service using Qwen-Image model."""

import time
import uuid
from pathlib import Path
from typing import Any

import torch
from loguru import logger

try:
    from diffusers import QwenImagePipeline
except ImportError:
    QwenImagePipeline = None

from datetime import UTC

from qwen_image_mcp.config import Settings
from qwen_image_mcp.schemas.image import (
    ImageGenerationRequest,
    ImageGenerationResponse,
    ImageMetadata,
)


class QwenImageService:
    """Service for generating images using Qwen-Image model."""

    def __init__(self, settings: Settings):
        self.settings = settings
        self.pipeline: Any = None
        self.device: str | None = None
        self.torch_dtype: torch.dtype | None = None
        self._initialize_device_config()

    def _initialize_device_config(self) -> None:
        """Initialize device and torch dtype configuration."""
        # Determine device
        if self.settings.device == "auto":
            if torch.cuda.is_available():
                self.device = "cuda"
                self.torch_dtype = torch.bfloat16
                logger.info("Using CUDA device with bfloat16 precision")
            else:
                self.device = "cpu"
                self.torch_dtype = torch.float32
                logger.info("Using CPU device with float32 precision")
        else:
            self.device = self.settings.device
            # Set appropriate dtype based on device
            if self.device == "cuda" and self.settings.torch_dtype == "auto":
                self.torch_dtype = torch.bfloat16
            elif self.settings.torch_dtype == "auto":
                self.torch_dtype = torch.float32
            else:
                dtype_map = {"float32": torch.float32, "bfloat16": torch.bfloat16}
                self.torch_dtype = dtype_map.get(
                    self.settings.torch_dtype, torch.float32
                )

    def _load_pipeline(self) -> None:
        """Load the Qwen-Image pipeline lazily."""
        if self.pipeline is not None:
            return

        if QwenImagePipeline is None:
            raise ImportError(
                "diffusers package not installed or QwenImagePipeline not available"
            )

        try:
            logger.info(f"Loading Qwen-Image model: {self.settings.model_name}")

            self.pipeline = QwenImagePipeline.from_pretrained(
                self.settings.model_name, torch_dtype=self.torch_dtype
            )
            self.pipeline = self.pipeline.to(self.device)
            logger.info(f"Model loaded successfully on {self.device}")

        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            # Fallback to CPU if CUDA fails
            if self.device == "cuda":
                logger.info("Attempting fallback to CPU")
                self.device = "cpu"
                self.torch_dtype = torch.float32
                try:
                    self.pipeline = QwenImagePipeline.from_pretrained(
                        self.settings.model_name, torch_dtype=self.torch_dtype
                    )
                    self.pipeline = self.pipeline.to(self.device)
                    logger.info("Successfully loaded model on CPU")
                except Exception as cpu_error:
                    logger.error(f"CPU fallback also failed: {cpu_error}")
                    raise
            else:
                raise

    def _get_dimensions(self, aspect_ratio: str) -> tuple[int, int]:
        """Get width and height for the specified aspect ratio."""
        if aspect_ratio in self.settings.aspect_ratios:
            return self.settings.aspect_ratios[aspect_ratio]
        else:
            # Fallback to default
            return self.settings.default_width, self.settings.default_height

    def _enhance_prompt(self, prompt: str, language: str = "en") -> str:
        """Add quality enhancement to the prompt."""
        quality_prompt = self.settings.quality_prompts.get(
            language, self.settings.quality_prompts["en"]
        )
        return f"{prompt}, {quality_prompt}"

    def _ensure_output_dir(self) -> Path:
        """Ensure output directory exists."""
        if self.settings.output_dir is None:
            raise ValueError("Output directory not configured")
        output_dir = Path(self.settings.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        return output_dir

    def _generate_filename(self, request: ImageGenerationRequest) -> str:
        """Generate a unique filename for the image."""
        timestamp = int(time.time())
        unique_id = str(uuid.uuid4())[:8]
        # Sanitize prompt for filename (take first 50 chars, replace special chars)
        prompt_part = "".join(
            c if c.isalnum() or c in "_ " else "" for c in request.prompt[:50]
        )
        prompt_part = prompt_part.replace(" ", "_").lower()
        return f"{timestamp}_{unique_id}_{prompt_part}.png"

    def _save_metadata(self, image_path: Path, metadata: ImageMetadata) -> None:
        """Save metadata alongside the generated image."""
        metadata_path = image_path.with_suffix(".json")
        try:
            with open(metadata_path, "w") as f:
                f.write(metadata.model_dump_json(indent=2))
        except Exception as e:
            logger.warning(f"Failed to save metadata: {e}")

    async def generate_image(
        self, request: ImageGenerationRequest
    ) -> ImageGenerationResponse:
        """Generate an image based on the request."""
        start_time = time.time()

        try:
            # Load pipeline if not already loaded
            self._load_pipeline()

            # Get dimensions and enhance prompt
            width, height = self._get_dimensions(request.aspect_ratio)
            enhanced_prompt = self._enhance_prompt(
                request.prompt, request.quality_prompt_lang
            )

            # Set up generator for reproducibility
            generator = None
            actual_seed = request.seed
            if actual_seed is not None:
                generator = torch.Generator(device=self.device).manual_seed(actual_seed)
            elif self.settings.default_seed is not None:
                actual_seed = self.settings.default_seed
                generator = torch.Generator(device=self.device).manual_seed(actual_seed)

            logger.info(f"Generating image: {request.prompt[:100]}...")

            # Generate image
            result = self.pipeline(
                prompt=enhanced_prompt,
                negative_prompt=request.negative_prompt or "",
                width=width,
                height=height,
                num_inference_steps=request.inference_steps,
                true_cfg_scale=request.cfg_scale,
                generator=generator,
            )

            image = result.images[0]
            generation_time = time.time() - start_time

            # Save image
            output_dir = self._ensure_output_dir()
            filename = self._generate_filename(request)
            image_path = output_dir / filename
            image.save(image_path)

            # Create and save metadata
            from datetime import datetime

            metadata = ImageMetadata(
                prompt=request.prompt,
                negative_prompt=request.negative_prompt,
                width=width,
                height=height,
                inference_steps=request.inference_steps,
                cfg_scale=request.cfg_scale,
                seed=actual_seed,
                model_name=self.settings.model_name,
                device=self.device or "unknown",
                torch_dtype=str(self.torch_dtype),
                generation_time=generation_time,
                timestamp=datetime.now(UTC),
            )
            self._save_metadata(image_path, metadata)

            logger.info(
                f"Image generated successfully in {generation_time:.2f}s: {filename}"
            )

            return ImageGenerationResponse(
                success=True,
                image_path=str(image_path),
                filename=filename,
                prompt_used=enhanced_prompt,
                parameters={
                    "width": width,
                    "height": height,
                    "inference_steps": request.inference_steps,
                    "cfg_scale": request.cfg_scale,
                    "seed": actual_seed,
                    "aspect_ratio": request.aspect_ratio,
                },
                generation_time=generation_time,
                error_message=None,
            )

        except Exception as e:
            generation_time = time.time() - start_time
            error_msg = f"Image generation failed: {e!s}"
            logger.error(error_msg)

            return ImageGenerationResponse(
                success=False,
                image_path=None,
                filename=None,
                prompt_used=None,
                parameters=None,
                generation_time=generation_time,
                error_message=error_msg,
            )

    def cleanup(self) -> None:
        """Clean up resources."""
        if self.pipeline is not None:
            del self.pipeline
            self.pipeline = None
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            logger.info("Pipeline cleaned up")
