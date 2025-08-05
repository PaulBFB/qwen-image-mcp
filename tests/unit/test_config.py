# tests/unit/test_config.py
"""Unit tests for configuration management."""

import tempfile
from pathlib import Path
from unittest.mock import patch

from qwen_image_mcp.config import Settings


class TestSettings:
    """Test cases for Settings configuration."""

    def test_default_settings(self):
        """Test default configuration values."""
        settings = Settings()

        # General settings
        assert settings.app_name == "Qwen Image MCP"
        assert settings.debug is False
        assert settings.log_level == "INFO"

        # Model configuration
        assert settings.model_name == "Qwen/Qwen-Image"
        assert settings.device == "auto"
        assert settings.torch_dtype == "auto"

        # Image generation defaults
        assert settings.default_width == 1664
        assert settings.default_height == 928
        assert settings.default_inference_steps == 50
        assert settings.default_cfg_scale == 4.0
        assert settings.default_seed is None

        # Quality prompts
        assert "en" in settings.quality_prompts
        assert "zh" in settings.quality_prompts
        assert settings.quality_prompts["en"] == "Ultra HD, 4K, cinematic composition."
        assert settings.quality_prompts["zh"] == "超清, 4K, 电影级构图"

        # Aspect ratios
        expected_ratios = {"1:1", "16:9", "9:16", "4:3", "3:4"}
        assert set(settings.aspect_ratios.keys()) == expected_ratios
        assert settings.aspect_ratios["16:9"] == (1664, 928)
        assert settings.aspect_ratios["1:1"] == (1328, 1328)

    def test_custom_settings(self):
        """Test custom configuration values."""
        settings = Settings(
            app_name="Custom MCP",
            debug=True,
            log_level="DEBUG",
            model_name="custom/model",
            device="cpu",
            torch_dtype="float32",
            default_inference_steps=75,
            default_cfg_scale=5.0,
            default_seed=42,
        )

        assert settings.app_name == "Custom MCP"
        assert settings.debug is True
        assert settings.log_level == "DEBUG"
        assert settings.model_name == "custom/model"
        assert settings.device == "cpu"
        assert settings.torch_dtype == "float32"
        assert settings.default_inference_steps == 75
        assert settings.default_cfg_scale == 5.0
        assert settings.default_seed == 42

    def test_path_resolution(self):
        """Test path resolution for project directories."""
        settings = Settings()

        # Project root should be resolved
        assert settings.project_root.is_absolute()
        assert settings.project_root.name == "qwen_image_mcp"

        # Data and output dirs should be under project root
        assert settings.data_dir.is_absolute()
        assert settings.output_dir.is_absolute()
        assert settings.data_dir.parent == settings.project_root
        assert settings.output_dir.parent == settings.project_root

    def test_custom_paths(self):
        """Test custom path configuration."""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            custom_data = temp_path / "custom_data"
            custom_output = temp_path / "custom_output"

            settings = Settings(data_dir=custom_data, output_dir=custom_output)

            assert settings.data_dir == custom_data
            assert settings.output_dir == custom_output

    def test_environment_variable_override(self):
        """Test environment variable configuration override."""
        with patch.dict(
            "os.environ",
            {
                "APP_NAME": "Env MCP",
                "DEBUG": "true",
                "LOG_LEVEL": "WARNING",
                "MODEL_NAME": "env/model",
                "DEVICE": "cuda",
                "DEFAULT_INFERENCE_STEPS": "30",
            },
        ):
            settings = Settings()

            assert settings.app_name == "Env MCP"
            assert settings.debug is True
            assert settings.log_level == "WARNING"
            assert settings.model_name == "env/model"
            assert settings.device == "cuda"
            assert settings.default_inference_steps == 30

    def test_aspect_ratios_immutability(self):
        """Test that aspect ratios contain expected values."""
        settings = Settings()

        # Test all expected aspect ratios are present
        expected_ratios = {
            "1:1": (1328, 1328),
            "16:9": (1664, 928),
            "9:16": (928, 1664),
            "4:3": (1472, 1140),
            "3:4": (1140, 1472),
        }

        for ratio, (width, height) in expected_ratios.items():
            assert settings.aspect_ratios[ratio] == (width, height)

    def test_quality_prompts_languages(self):
        """Test quality prompts for different languages."""
        settings = Settings()

        # Should contain both English and Chinese prompts
        assert len(settings.quality_prompts) >= 2
        assert "en" in settings.quality_prompts
        assert "zh" in settings.quality_prompts

        # Prompts should not be empty
        assert len(settings.quality_prompts["en"]) > 0
        assert len(settings.quality_prompts["zh"]) > 0

        # English prompt should contain quality keywords
        en_prompt = settings.quality_prompts["en"].lower()
        assert any(
            keyword in en_prompt for keyword in ["hd", "4k", "quality", "cinematic"]
        )

    def test_data_dir_validator(self):
        """Test data directory path validator."""
        # Test with None (should use project_root/data)
        settings = Settings(data_dir=None)
        assert settings.data_dir.name == "data"
        assert settings.data_dir.parent == settings.project_root

        # Test with custom path
        with tempfile.TemporaryDirectory() as temp_dir:
            custom_path = Path(temp_dir) / "custom"
            settings = Settings(data_dir=str(custom_path))
            assert settings.data_dir == custom_path

    def test_output_dir_validator(self):
        """Test output directory path validator."""
        # Test with None (should use project_root/outputs)
        settings = Settings(output_dir=None)
        assert settings.output_dir.name == "outputs"
        assert settings.output_dir.parent == settings.project_root

        # Test with custom path
        with tempfile.TemporaryDirectory() as temp_dir:
            custom_path = Path(temp_dir) / "custom_outputs"
            settings = Settings(output_dir=str(custom_path))
            assert settings.output_dir == custom_path

    def test_settings_model_config(self):
        """Test Pydantic model configuration."""
        settings = Settings()

        # Check that the model config is set correctly
        assert settings.model_config["env_file"] == ".env"
        assert settings.model_config["env_file_encoding"] == "utf-8"
        assert settings.model_config["case_sensitive"] is False
        assert settings.model_config["extra"] == "ignore"
