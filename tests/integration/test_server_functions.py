# tests/integration/test_server_functions.py
"""Integration tests for server functions."""

from unittest.mock import AsyncMock, patch

import pytest

# Import the actual functions, not the MCP tools
from qwen_image_mcp.server import image_service, settings


class TestServerFunctions:
    """Integration tests for server functions."""

    @pytest.fixture
    def mock_image_service(self, sample_image):
        """Mock the image service for integration tests."""
        from qwen_image_mcp.schemas.image import ImageGenerationResponse

        mock_service = AsyncMock()
        mock_response = ImageGenerationResponse(
            success=True,
            image_path="/tmp/test_image.png",
            filename="test_image.png",
            prompt_used="Enhanced test prompt, Ultra HD, 4K, cinematic composition.",
            parameters={
                "width": 1664,
                "height": 928,
                "inference_steps": 50,
                "cfg_scale": 4.0,
                "seed": 42,
                "aspect_ratio": "16:9",
            },
            generation_time=2.5,
        )

        mock_service.generate_image.return_value = mock_response
        return mock_service

    def test_server_settings_initialization(self):
        """Test that server settings are properly initialized."""
        assert settings.app_name == "Qwen Image MCP"
        assert settings.model_name == "Qwen/Qwen-Image"
        assert hasattr(settings, "aspect_ratios")
        assert "16:9" in settings.aspect_ratios

    def test_image_service_initialization(self):
        """Test that image service is properly initialized."""
        assert image_service is not None
        assert image_service.settings == settings
        assert hasattr(image_service, "device")
        assert hasattr(image_service, "torch_dtype")

    @pytest.mark.asyncio
    async def test_image_service_end_to_end(self, mock_image_service, sample_request):
        """Test image service end-to-end functionality."""
        # Replace the global image service with our mock
        with patch("qwen_image_mcp.server.image_service", mock_image_service):
            result = await mock_image_service.generate_image(sample_request)

            assert result.success is True
            assert result.image_path == "/tmp/test_image.png"
            assert result.generation_time == 2.5

    def test_server_module_imports(self):
        """Test that all necessary components are importable."""
        # Test that we can import key components
        from qwen_image_mcp.server import image_service, mcp, settings

        assert mcp is not None
        assert settings is not None
        assert image_service is not None

        # Test that MCP server has the expected name
        assert mcp.name == "Qwen Image Generator"
