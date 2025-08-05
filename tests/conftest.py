# tests/conftest.py
"""Pytest configuration and fixtures."""

import tempfile
from pathlib import Path
from unittest.mock import Mock, patch

import pytest
from PIL import Image

from qwen_image_mcp.config import Settings
from qwen_image_mcp.schemas.image import ImageGenerationRequest


@pytest.fixture
def temp_output_dir():
    """Create a temporary output directory for tests."""
    with tempfile.TemporaryDirectory() as temp_dir:
        yield Path(temp_dir)


@pytest.fixture
def test_settings(temp_output_dir):
    """Create test settings with temporary directories."""
    return Settings(
        output_dir=temp_output_dir,
        model_name="test/model",
        device="cpu",
        torch_dtype="float32",
        debug=True,
        log_level="DEBUG",
    )


@pytest.fixture
def sample_image():
    """Create a sample PIL image for testing."""
    # Create a simple 100x100 red image
    image = Image.new("RGB", (100, 100), color="red")
    return image


@pytest.fixture
def mock_pipeline(sample_image):
    """Mock DiffusionPipeline for testing."""
    mock_pipe = Mock()
    mock_result = Mock()
    mock_result.images = [sample_image]
    mock_pipe.return_value = mock_result
    mock_pipe.to.return_value = mock_pipe
    return mock_pipe


@pytest.fixture
def mock_diffusion_pipeline(mock_pipeline):
    """Mock the DiffusionPipeline class."""
    with patch(
        "qwen_image_mcp.image_service.DiffusionPipeline", mock_pipeline.__class__
    ) as mock_class:
        mock_class.from_pretrained = Mock(return_value=mock_pipeline)
        yield mock_class


@pytest.fixture
def mock_torch():
    """Mock torch functions."""
    with (
        patch("torch.cuda.is_available", return_value=False),
        patch("torch.cuda.empty_cache"),
        patch("torch.Generator") as mock_generator,
    ):
        mock_gen_instance = Mock()
        mock_generator.return_value = mock_gen_instance
        mock_gen_instance.manual_seed.return_value = mock_gen_instance
        yield {"generator": mock_generator, "generator_instance": mock_gen_instance}


@pytest.fixture
def sample_request():
    """Create a sample image generation request."""
    return ImageGenerationRequest(
        prompt="A beautiful landscape",
        negative_prompt="ugly, blurry",
        aspect_ratio="16:9",
        inference_steps=20,
        cfg_scale=4.0,
        seed=42,
        quality_prompt_lang="en",
    )


@pytest.fixture
def sample_request_no_seed():
    """Create a sample request without seed."""
    return ImageGenerationRequest(
        prompt="A beautiful landscape",
        aspect_ratio="1:1",
        inference_steps=30,
        cfg_scale=5.0,
    )
