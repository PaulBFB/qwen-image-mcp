# tests/unit/test_image_service.py
"""Unit tests for QwenImageService."""

import json
from pathlib import Path
from unittest.mock import Mock, patch

import pytest
import torch

from qwen_image_mcp.image_service import QwenImageService
from qwen_image_mcp.schemas.image import ImageGenerationRequest


class TestQwenImageService:
    """Test cases for QwenImageService."""

    def test_init_with_auto_device_cpu(self, test_settings, mock_torch):
        """Test initialization with auto device selection (CPU)."""
        service = QwenImageService(test_settings)

        assert service.device == "cpu"
        assert service.torch_dtype == torch.float32
        assert service.pipeline is None

    def test_init_with_explicit_device(self, test_settings):
        """Test initialization with explicit device."""
        test_settings.device = "cuda"
        test_settings.torch_dtype = "bfloat16"

        service = QwenImageService(test_settings)

        assert service.device == "cuda"
        assert service.torch_dtype == torch.bfloat16

    @pytest.mark.asyncio
    async def test_generate_image_success(
        self,
        test_settings,
        mock_diffusion_pipeline,
        mock_torch,
        sample_request,
        sample_image,
    ):
        """Test successful image generation."""
        service = QwenImageService(test_settings)

        # Mock time for consistent testing (start_time, generation_time_calc, filename_time)
        with patch("time.time", side_effect=[1000.0, 1002.5, 1003.0]):
            response = await service.generate_image(sample_request)

        # Verify response
        assert response.success is True
        assert response.image_path is not None
        assert response.filename is not None
        assert response.prompt_used.startswith("A beautiful landscape")
        assert "Ultra HD, 4K, cinematic composition" in response.prompt_used
        assert (
            response.generation_time == 2.5
        )  # Total time from start to generation_time_calc
        assert response.parameters["width"] == 1664  # 16:9 aspect ratio
        assert response.parameters["height"] == 928
        assert response.parameters["seed"] == 42

        # Verify pipeline was called correctly
        mock_diffusion_pipeline.from_pretrained.assert_called_once_with(
            "test/model", torch_dtype=torch.float32
        )
        pipeline_instance = mock_diffusion_pipeline.from_pretrained.return_value
        pipeline_instance.to.assert_called_once_with("cpu")

        # Verify image was saved
        image_path = Path(response.image_path)
        assert image_path.exists()
        assert image_path.suffix == ".png"

        # Verify metadata was saved
        metadata_path = image_path.with_suffix(".json")
        assert metadata_path.exists()
        with open(metadata_path) as f:
            metadata = json.load(f)
        assert metadata["prompt"] == sample_request.prompt
        assert metadata["seed"] == 42

    @pytest.mark.asyncio
    async def test_generate_image_without_seed(
        self, test_settings, mock_diffusion_pipeline, mock_torch, sample_request_no_seed
    ):
        """Test image generation without explicit seed."""
        service = QwenImageService(test_settings)

        response = await service.generate_image(sample_request_no_seed)

        assert response.success is True
        assert response.parameters["seed"] is None  # No seed provided or default

    @pytest.mark.asyncio
    async def test_generate_image_with_default_seed(
        self, test_settings, mock_diffusion_pipeline, mock_torch, sample_request_no_seed
    ):
        """Test image generation with default seed from settings."""
        test_settings.default_seed = 123
        service = QwenImageService(test_settings)

        response = await service.generate_image(sample_request_no_seed)

        assert response.success is True
        assert response.parameters["seed"] == 123

    @pytest.mark.asyncio
    async def test_generate_image_chinese_quality_prompt(
        self, test_settings, mock_diffusion_pipeline, mock_torch, sample_image
    ):
        """Test image generation with Chinese quality prompt."""
        service = QwenImageService(test_settings)

        request = ImageGenerationRequest(prompt="美丽的风景", quality_prompt_lang="zh")

        response = await service.generate_image(request)

        assert response.success is True
        assert "超清, 4K, 电影级构图" in response.prompt_used

    @pytest.mark.asyncio
    async def test_generate_image_different_aspect_ratios(
        self, test_settings, mock_diffusion_pipeline, mock_torch, sample_image
    ):
        """Test image generation with different aspect ratios."""
        service = QwenImageService(test_settings)

        test_cases = [
            ("1:1", 1328, 1328),
            ("9:16", 928, 1664),
            ("4:3", 1472, 1140),
            ("3:4", 1140, 1472),
        ]

        for ratio, expected_width, expected_height in test_cases:
            request = ImageGenerationRequest(prompt="Test image", aspect_ratio=ratio)

            response = await service.generate_image(request)

            assert response.success is True
            assert response.parameters["width"] == expected_width
            assert response.parameters["height"] == expected_height

    @pytest.mark.asyncio
    async def test_generate_image_pipeline_failure(
        self, test_settings, mock_diffusion_pipeline, mock_torch
    ):
        """Test handling of pipeline loading failure."""
        # Make pipeline loading fail
        mock_diffusion_pipeline.from_pretrained.side_effect = Exception(
            "Model loading failed"
        )

        service = QwenImageService(test_settings)
        request = ImageGenerationRequest(prompt="Test")

        response = await service.generate_image(request)

        assert response.success is False
        assert "Model loading failed" in response.error_message
        assert response.generation_time > 0

    @pytest.mark.asyncio
    async def test_generate_image_cuda_fallback(
        self, test_settings, mock_diffusion_pipeline, sample_image
    ):
        """Test CUDA to CPU fallback on failure."""
        # Set up CUDA environment but make it fail
        test_settings.device = "auto"

        # Mock CUDA as available but failing
        with (
            patch("torch.cuda.is_available", return_value=True),
            patch("torch.Generator"),
        ):
            # First call (CUDA) fails, second call (CPU) succeeds
            mock_pipeline_cpu = Mock()
            mock_result = Mock()
            mock_result.images = [sample_image]
            mock_pipeline_cpu.return_value = mock_result
            mock_pipeline_cpu.to.return_value = mock_pipeline_cpu

            mock_diffusion_pipeline.from_pretrained.side_effect = [
                Exception("CUDA out of memory"),  # First call fails
                mock_pipeline_cpu,  # Second call succeeds
            ]

            service = QwenImageService(test_settings)

            # This should trigger the fallback in _load_pipeline
            service._load_pipeline()

            # Should have fallen back to CPU
            assert service.device == "cpu"
            assert service.torch_dtype == torch.float32

    def test_get_dimensions(self, test_settings):
        """Test dimension calculation for aspect ratios."""
        service = QwenImageService(test_settings)

        # Test valid aspect ratios
        assert service._get_dimensions("1:1") == (1328, 1328)
        assert service._get_dimensions("16:9") == (1664, 928)

        # Test invalid aspect ratio (should return default)
        assert service._get_dimensions("invalid") == (1664, 928)

    def test_enhance_prompt(self, test_settings):
        """Test prompt enhancement with quality prompts."""
        service = QwenImageService(test_settings)

        # Test English enhancement
        enhanced = service._enhance_prompt("A beautiful scene", "en")
        assert enhanced == "A beautiful scene, Ultra HD, 4K, cinematic composition."

        # Test Chinese enhancement
        enhanced = service._enhance_prompt("美丽的场景", "zh")
        assert enhanced == "美丽的场景, 超清, 4K, 电影级构图"

        # Test unknown language (should default to English)
        enhanced = service._enhance_prompt("A scene", "fr")
        assert enhanced == "A scene, Ultra HD, 4K, cinematic composition."

    def test_generate_filename(self, test_settings):
        """Test filename generation."""
        service = QwenImageService(test_settings)

        request = ImageGenerationRequest(prompt="A beautiful landscape with mountains")

        with (
            patch("time.time", return_value=1234567890),
            patch("uuid.uuid4") as mock_uuid,
        ):
            mock_uuid_obj = Mock()
            mock_uuid_obj.__str__ = Mock(
                return_value="abcdef12-3456-7890-abcd-ef1234567890"
            )
            mock_uuid.return_value = mock_uuid_obj

            filename = service._generate_filename(request)

            assert filename.startswith("1234567890_abcdef12_")
            assert filename.endswith(".png")
            assert "beautiful_landscape_with_mountains" in filename

    def test_cleanup(self, test_settings, mock_diffusion_pipeline, mock_torch):
        """Test resource cleanup."""
        service = QwenImageService(test_settings)

        # Load pipeline first
        service._load_pipeline()
        assert service.pipeline is not None

        # Clean up
        with patch("torch.cuda.empty_cache"):
            service.cleanup()

        assert service.pipeline is None

    def test_ensure_output_dir(self, test_settings, temp_output_dir):
        """Test output directory creation."""
        service = QwenImageService(test_settings)

        # Remove the directory to test creation
        temp_output_dir.rmdir()
        assert not temp_output_dir.exists()

        # Should create the directory
        result_dir = service._ensure_output_dir()

        assert result_dir.exists()
        assert result_dir.is_dir()
        assert result_dir == temp_output_dir
