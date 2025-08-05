# tests/integration/test_dependencies.py
"""Integration tests for dependency validation.

These tests intentionally avoid mocking to catch real dependency issues
that comprehensive unit test mocking might mask.
"""

import pytest


class TestDependencyValidation:
    """Test that all required dependencies can be imported and basic functionality works."""

    def test_transformers_import(self):
        """Verify transformers library can be imported."""
        try:
            import transformers

            # Check that we can access key classes
            assert hasattr(transformers, "AutoTokenizer")
            assert hasattr(transformers, "AutoModel")
        except ImportError as e:
            pytest.fail(f"transformers library not available: {e}")

    def test_diffusers_qwen_pipeline_import(self):
        """Verify QwenImagePipeline can be imported from diffusers."""
        try:
            from diffusers import QwenImagePipeline

            # Verify it's a class we can inspect
            assert QwenImagePipeline is not None
            assert hasattr(QwenImagePipeline, "from_pretrained")
        except ImportError as e:
            pytest.fail(f"QwenImagePipeline not available in diffusers: {e}")

    def test_torch_dependencies(self):
        """Verify PyTorch and related dependencies are available."""
        try:
            import torch

            # Check CUDA availability (should not fail even if CUDA unavailable)
            cuda_available = torch.cuda.is_available()
            assert isinstance(cuda_available, bool)

            # Verify Generator class exists
            assert hasattr(torch, "Generator")
        except ImportError as e:
            pytest.fail(f"PyTorch dependencies not available: {e}")

    def test_pipeline_instantiation_dependencies(self):
        """Test that QwenImagePipeline dependencies load without model download.

        This test verifies that all transitive dependencies (transformers, etc.)
        are available by attempting to access the pipeline class and its methods
        without actually downloading models.
        """
        try:
            from diffusers import QwenImagePipeline

            # Test that the class can be inspected without instantiation
            assert hasattr(QwenImagePipeline, "from_pretrained")
            assert hasattr(QwenImagePipeline, "__init__")

            # Try to access the model configuration (this should load transformers internally)
            # We expect this to fail with a model not found error, not an import error
            try:
                # Use a non-existent model to avoid downloads
                QwenImagePipeline.from_pretrained(
                    "non/existent/model", local_files_only=True
                )
            except Exception as e:
                # We expect this to fail, but NOT with ImportError or ModuleNotFoundError
                error_type = type(e).__name__
                assert error_type not in ["ImportError", "ModuleNotFoundError"], (
                    f"Dependency issue detected: {e}"
                )
                # Expected errors: OSError, ValueError, etc. (model not found)

        except ImportError as e:
            pytest.fail(f"Pipeline instantiation dependencies not available: {e}")


class TestImageServiceDependencyIntegration:
    """Test QwenImageService with real dependencies but minimal model interaction."""

    def test_image_service_import_chain(self):
        """Test that QwenImageService can import all its dependencies."""
        try:
            from qwen_image_mcp.config import Settings
            from qwen_image_mcp.image_service import QwenImageService

            # Create service with test settings (no model loading yet)
            settings = Settings(
                model_name="test/model", device="cpu", output_dir="/tmp/test_output"
            )
            service = QwenImageService(settings)

            # Verify device initialization worked (tests torch import)
            assert service.device == "cpu"
            assert service.torch_dtype is not None

        except ImportError as e:
            pytest.fail(f"QwenImageService dependency chain broken: {e}")

    def test_lazy_loading_dependency_check(self):
        """Test that lazy loading preparation doesn't fail on imports."""
        try:
            from qwen_image_mcp.config import Settings
            from qwen_image_mcp.image_service import QwenImageService

            settings = Settings(
                model_name="non/existent/model",
                device="cpu",
                output_dir="/tmp/test_output",
            )
            service = QwenImageService(settings)

            # This should fail with model not found, not import errors
            try:
                service._load_pipeline()
            except Exception as e:
                error_type = type(e).__name__
                error_msg = str(e).lower()

                # Should NOT be dependency issues
                assert error_type not in ["ImportError", "ModuleNotFoundError"], (
                    f"Dependency issue in lazy loading: {e}"
                )

                # Should be model loading issues
                assert any(
                    keyword in error_msg
                    for keyword in [
                        "model",
                        "repository",
                        "revision",
                        "not found",
                        "does not exist",
                    ]
                ), f"Unexpected error type in lazy loading: {e}"

        except ImportError as e:
            pytest.fail(f"Lazy loading dependency check failed: {e}")
