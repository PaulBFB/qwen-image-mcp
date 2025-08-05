# tests/unit/test_schemas.py
"""Unit tests for Pydantic schemas."""

from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from qwen_image_mcp.schemas.image import (
    ImageGenerationRequest,
    ImageGenerationResponse,
    ImageMetadata,
)


class TestImageGenerationRequest:
    """Test cases for ImageGenerationRequest schema."""

    def test_valid_request_minimal(self):
        """Test minimal valid request."""
        request = ImageGenerationRequest(prompt="A beautiful landscape")

        assert request.prompt == "A beautiful landscape"
        assert request.negative_prompt is None
        assert request.aspect_ratio == "16:9"  # default
        assert request.inference_steps == 50  # default
        assert request.cfg_scale == 4.0  # default
        assert request.seed is None
        assert request.quality_prompt_lang == "en"  # default

    def test_valid_request_full(self):
        """Test fully specified valid request."""
        request = ImageGenerationRequest(
            prompt="A serene mountain scene",
            negative_prompt="ugly, blurry",
            aspect_ratio="1:1",
            inference_steps=75,
            cfg_scale=5.5,
            seed=42,
            quality_prompt_lang="zh",
        )

        assert request.prompt == "A serene mountain scene"
        assert request.negative_prompt == "ugly, blurry"
        assert request.aspect_ratio == "1:1"
        assert request.inference_steps == 75
        assert request.cfg_scale == 5.5
        assert request.seed == 42
        assert request.quality_prompt_lang == "zh"

    def test_empty_prompt_validation(self):
        """Test that empty prompt is rejected."""
        with pytest.raises(ValidationError) as exc_info:
            ImageGenerationRequest(prompt="")

        assert "at least 1 character" in str(exc_info.value)

    def test_invalid_aspect_ratio(self):
        """Test that invalid aspect ratio is rejected."""
        with pytest.raises(ValidationError) as exc_info:
            ImageGenerationRequest(prompt="Test", aspect_ratio="invalid")

        assert "Aspect ratio must be one of" in str(exc_info.value)

    def test_inference_steps_validation(self):
        """Test inference steps validation."""
        # Too low
        with pytest.raises(ValidationError) as exc_info:
            ImageGenerationRequest(prompt="Test", inference_steps=10)
        assert "greater than or equal to 20" in str(exc_info.value)

        # Too high
        with pytest.raises(ValidationError) as exc_info:
            ImageGenerationRequest(prompt="Test", inference_steps=150)
        assert "less than or equal to 100" in str(exc_info.value)

        # Valid boundaries
        request_low = ImageGenerationRequest(prompt="Test", inference_steps=20)
        assert request_low.inference_steps == 20

        request_high = ImageGenerationRequest(prompt="Test", inference_steps=100)
        assert request_high.inference_steps == 100

    def test_cfg_scale_validation(self):
        """Test CFG scale validation."""
        # Too low
        with pytest.raises(ValidationError) as exc_info:
            ImageGenerationRequest(prompt="Test", cfg_scale=2.0)
        assert "greater than or equal to 3" in str(exc_info.value)

        # Too high
        with pytest.raises(ValidationError) as exc_info:
            ImageGenerationRequest(prompt="Test", cfg_scale=8.0)
        assert "less than or equal to 7" in str(exc_info.value)

        # Valid boundaries
        request_low = ImageGenerationRequest(prompt="Test", cfg_scale=3.0)
        assert request_low.cfg_scale == 3.0

        request_high = ImageGenerationRequest(prompt="Test", cfg_scale=7.0)
        assert request_high.cfg_scale == 7.0

    def test_quality_prompt_lang_validation(self):
        """Test quality prompt language validation."""
        # Valid languages
        request_en = ImageGenerationRequest(prompt="Test", quality_prompt_lang="en")
        assert request_en.quality_prompt_lang == "en"

        request_zh = ImageGenerationRequest(prompt="Test", quality_prompt_lang="zh")
        assert request_zh.quality_prompt_lang == "zh"

        # Invalid language should raise error
        with pytest.raises(ValidationError) as exc_info:
            ImageGenerationRequest(prompt="Test", quality_prompt_lang="fr")
        assert "Input should be 'en' or 'zh'" in str(exc_info.value)


class TestImageGenerationResponse:
    """Test cases for ImageGenerationResponse schema."""

    def test_successful_response(self):
        """Test successful response creation."""
        response = ImageGenerationResponse(
            success=True,
            image_path="/path/to/image.png",
            filename="image.png",
            prompt_used="Enhanced prompt",
            parameters={"width": 1664, "height": 928},
            generation_time=2.5,
        )

        assert response.success is True
        assert response.image_path == "/path/to/image.png"
        assert response.filename == "image.png"
        assert response.prompt_used == "Enhanced prompt"
        assert response.parameters == {"width": 1664, "height": 928}
        assert response.generation_time == 2.5
        assert response.error_message is None
        assert isinstance(response.timestamp, datetime)

    def test_failed_response(self):
        """Test failed response creation."""
        response = ImageGenerationResponse(
            success=False, error_message="Generation failed", generation_time=1.0
        )

        assert response.success is False
        assert response.error_message == "Generation failed"
        assert response.generation_time == 1.0
        assert response.image_path is None
        assert response.filename is None
        assert response.prompt_used is None
        assert response.parameters is None

    def test_response_json_serialization(self):
        """Test JSON serialization with datetime."""
        response = ImageGenerationResponse(success=True)
        json_data = response.model_dump_json()

        assert '"success":true' in json_data
        assert '"timestamp":' in json_data
        # Should contain ISO format timestamp
        assert "T" in json_data  # ISO format contains 'T'


class TestImageMetadata:
    """Test cases for ImageMetadata schema."""

    def test_metadata_creation(self):
        """Test metadata creation with all fields."""
        timestamp = datetime.now(UTC)

        metadata = ImageMetadata(
            prompt="Test prompt",
            negative_prompt="Test negative",
            width=1664,
            height=928,
            inference_steps=50,
            cfg_scale=4.0,
            seed=42,
            model_name="Qwen/Qwen-Image",
            device="cuda",
            torch_dtype="bfloat16",
            generation_time=2.5,
            timestamp=timestamp,
        )

        assert metadata.prompt == "Test prompt"
        assert metadata.negative_prompt == "Test negative"
        assert metadata.width == 1664
        assert metadata.height == 928
        assert metadata.inference_steps == 50
        assert metadata.cfg_scale == 4.0
        assert metadata.seed == 42
        assert metadata.model_name == "Qwen/Qwen-Image"
        assert metadata.device == "cuda"
        assert metadata.torch_dtype == "bfloat16"
        assert metadata.generation_time == 2.5
        assert metadata.timestamp == timestamp

    def test_metadata_json_serialization(self):
        """Test metadata JSON serialization."""
        metadata = ImageMetadata(
            prompt="Test",
            negative_prompt=None,
            width=100,
            height=100,
            inference_steps=20,
            cfg_scale=3.0,
            seed=None,
            model_name="test",
            device="cpu",
            torch_dtype="float32",
            generation_time=1.0,
            timestamp=datetime(2024, 1, 1, 12, 0, 0, tzinfo=UTC),
        )

        json_data = metadata.model_dump_json()

        assert '"prompt":"Test"' in json_data
        assert '"negative_prompt":null' in json_data
        assert '"timestamp":"2024-01-01T12:00:00Z"' in json_data
