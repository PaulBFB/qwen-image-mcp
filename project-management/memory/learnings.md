# Development Learnings

## Project Setup
- **Template Used**: cookiecutter-claude-code
- **Creation Date**: 2025-08-05

## Architecture Patterns

### MCP Server Architecture
- **FastMCP Framework**: Provides rapid MCP server development with built-in protocol compliance
- **Async/Await Patterns**: Essential for MCP server operations and non-blocking image generation
- **Pydantic Integration**: Critical for MCP message validation and type safety
- **Modular Design**: Separate concerns between server logic, model integration, and configuration

### ML Integration Patterns
- **Model Loading Strategy**: Use lazy loading and CPU fallback for development environments
- **Memory Management**: Critical for PyTorch/CUDA operations, implement proper cleanup
- **Pipeline Architecture**: Separate model loading, inference, and post-processing concerns

## Testing Insights

### MCP Server Testing
- **Async Test Patterns**: Use pytest-asyncio for testing MCP server endpoints
- **Mock Strategy**: Mock PyTorch model loading in unit tests for fast execution
- **Integration Testing**: Test end-to-end MCP protocol compliance separately from model inference
- **Fixture Organization**: Create reusable fixtures for mock models and test data

### ML Component Testing
- **Model Mocking**: Mock entire PyTorch pipelines to avoid GPU dependencies in CI/CD
- **CPU-Only Testing**: Use CPU-only PyTorch installations for development testing
- **Image Generation Testing**: Test with small, fast models or mock outputs for unit tests

## Performance Optimizations

### Model Inference
- **Lazy Loading**: Load models only when first requested to reduce startup time
- **Batch Processing**: Consider batching multiple image requests for efficiency
- **Memory Cleanup**: Implement proper CUDA memory cleanup after inference

## Integration Challenges

### PyTorch/CUDA Issues
- **CUDA Out of Memory**: Implement fallback to CPU, proper memory management
- **Development Environment**: Use CPU-only installations to avoid GPU requirements
- **Type Checking**: ML libraries often lack complete type annotations, use selective ignoring

### MCP Protocol Compliance
- **Message Validation**: Ensure all MCP messages follow protocol specification
- **Error Handling**: Implement proper error responses that comply with MCP protocol
- **Connection Management**: Handle client disconnections and reconnections gracefully

## Full Implementation Learnings (2025-08-05)

### FastMCP Framework Insights
- **Rapid Prototyping**: FastMCP enables MCP server creation in hours vs days with manual implementation
- **Built-in Compliance**: Automatic MCP protocol validation and message handling eliminates protocol errors
- **Tool Registration**: Simple decorator pattern (@mcp.tool) abstracts complex MCP tool registration
- **Resource Management**: @mcp.resource decorator provides clean way to expose configuration and help
- **Development Mode**: Built-in dev inspector invaluable for testing tools before Claude Desktop integration

### ML Model Integration Patterns
- **Lazy Loading Strategy**: Essential for development environments and testing - load models only when needed
- **Device Detection Logic**: Automatic CUDA→CPU fallback critical for broad compatibility across development environments
- **Memory Management**: PyTorch CUDA memory requires explicit cleanup (torch.cuda.empty_cache()) in cleanup handlers
- **Import Safety**: Conditional imports (try/except) necessary for environments without ML dependencies

### Testing Complex Systems
- **Async Test Patterns**: pytest-asyncio essential for testing MCP server endpoints properly
- **ML Model Mocking**: Comprehensive mocking of PyTorch pipelines prevents CI/CD environment issues
- **Fixture Design**: Reusable fixtures for mock models, settings, and request objects improve test maintainability
- **Time Mocking**: Complex async operations require multiple time.time() mock values with side_effect
- **Integration vs Unit**: Unit tests should mock everything; integration tests validate end-to-end flows

### Configuration Architecture
- **Pydantic Settings**: Runtime validation + environment variable support + JSON schema generation ideal for MCP
- **Path Management**: field_validator patterns enable flexible path configuration with sensible defaults
- **Quality Prompts**: Language-specific enhancement prompts significantly improve image generation quality
- **Aspect Ratio Presets**: Predefined dimension mappings prevent user errors and improve UX

### Error Handling Patterns
- **Graceful Degradation**: CUDA failures should fallback to CPU transparently
- **Specific Exceptions**: Catch specific errors (ImportError, CUDA OOM) rather than bare except
- **User-Friendly Messages**: Error messages should guide users toward solutions
- **Cleanup on Failure**: Always cleanup resources even when operations fail

### Development Workflow Discoveries
- **src/ Layout Benefits**: Prevents accidental relative imports and ensures testing against installed package
- **uv Performance**: 10-100x faster package management significantly improves development iteration speed
- **Quality Gates**: Automated test/format/type checking catches issues before they reach production
- **Memory Documentation**: Systematic session tracking prevents knowledge loss across development sessions

## Transitive Dependency Detection Challenges (2025-08-05)

### The Missing Transformers Dependency Issue
- **Problem**: `transformers` library was missing from pyproject.toml dependencies, but tests passed
- **Root Cause**: Comprehensive test mocking in `conftest.py` prevented real dependency imports during testing
- **Discovery**: Only found when testing in production (Claude Desktop integration)

### Why Comprehensive Mocking Masks Dependencies
- **Extensive Mocking**: Tests mock `QwenImagePipeline`, `torch`, and all ML components completely
- **Import Chain Breaking**: Mocking prevents the real import chain: `diffusers.QwenImagePipeline` → `transformers`
- **Lazy Loading Impact**: `_load_pipeline()` method only executes on first real usage, not during testing
- **False Confidence**: Tests achieve high coverage (81.40%) but miss critical production dependencies

### Testing Strategy Solutions
- **Dependency Validation Tests**: Created `tests/integration/test_dependencies.py` with real imports
- **Smoke Tests**: Test import chains without full model instantiation to catch missing dependencies
- **Partial Mocking**: Consider mocking execution but preserving import chains
- **Integration Test Expansion**: Tests that verify dependency availability without mocking

### Additional Dependencies Discovered
- **transformers**: Required by QwenImagePipeline for tokenization and model components
- **accelerate**: Needed for optimized model loading and memory management
- **Both**: Transitive dependencies not directly imported by our code but required at runtime

### Future Prevention Strategies
- **Import Validation**: Add explicit import tests for all critical transitive dependencies
- **Dependency Smoke Tests**: Test pipeline class instantiation with non-existent models (catches import errors)
- **CI/CD Integration**: Run dependency validation tests in clean environments
- **Documentation**: Clearly document the dependency chain and why each library is needed

## Bleeding-Edge Model Integration Learnings (2025-08-05)

### Real-World Debugging Experience
- **Timeline Awareness**: Qwen-Image was released August 4, 2025 - the same day we encountered the integration issue
- **Dependency Lag**: Brand new models often require development versions of supporting libraries
- **Release Cycle Understanding**: Critical to check model release dates against supporting library stable releases
- **Documentation Gaps**: Newly released models may have incomplete or evolving documentation

### Development Dependency Management
- **Git Dependencies**: Python projects can use `package @ git+https://github.com/org/repo` syntax for bleeding-edge versions
- **Hatch Configuration**: `allow-direct-references = true` required in `[tool.hatch.metadata]` for git dependencies
- **Version Pinning**: Development versions like `0.35.0.dev0` provide access to unreleased features
- **Risk Assessment**: Development dependencies trade stability for latest features - appropriate for research/prototyping

### QwenImagePipeline Integration Insights
- **API Consistency**: QwenImagePipeline maintains same parameter structure as other diffusion pipelines
- **Import Path Changes**: Simple switch from `diffusers.DiffusionPipeline` to `diffusers.QwenImagePipeline`
- **Parameter Compatibility**: All existing parameters (prompt, negative_prompt, width, height, etc.) supported
- **Infrastructure Preservation**: Device detection, error handling, and metadata generation remain intact

### Test Suite Adaptation
- **Mock Updates**: Changing underlying implementations requires updating test fixture mocks
- **Import Mocking**: Test fixtures must mock the correct import path after code changes
- **Regression Prevention**: Comprehensive test coverage ensures changes don't break existing functionality
- **Documentation Synchronization**: Update fixture docstrings to reflect new implementations being mocked

### Quality Gate Validation Patterns
- **Incremental Verification**: Run quality gates after each major change to catch issues early
- **Coverage Maintenance**: Ensure test coverage remains above thresholds despite implementation changes
- **Type Safety**: MyPy catches import and usage errors when switching between similar APIs
- **Formatting Consistency**: Automated formatting prevents style drift during rapid development

## Pre-commit Hook & Type System Learnings (Previous Session)

### Pre-commit Hook Management
- **Version Synchronization**: Critical to keep pre-commit hook versions aligned with local tool installations
- **YAML Configuration**: Syntax errors in .pre-commit-config.yaml cause complete hook system failure
- **Tool Integration**: Pre-commit provides consistent quality enforcement across entire development team
- **ML Library Challenges**: Machine learning libraries often lack comprehensive type annotations, requiring special configuration

### MyPy Configuration for ML Projects
- **Selective Error Disabling**: More maintainable to disable specific error codes than scatter type: ignore comments
- **Library-Specific Overrides**: ML libraries (diffusers, torch, fastmcp) need custom mypy overrides for compatibility
- **Import Strategy**: Use ignore_missing_imports for third-party ML libraries without complete type stubs
- **Strict Mode Adaptation**: MyPy strict mode requires extensive configuration for mixed ML/web application stacks

### Type System Optimization Patterns
- **Pydantic Integration**: Settings classes with defaults conflict with strict MyPy call-arg checking
- **Literal Types**: Essential for API parameter validation (e.g., quality_prompt_lang: Literal["en", "zh"])
- **Timezone Handling**: datetime.UTC preferred over timezone.utc for Python 3.12+ compatibility
- **Error Code Management**: Strategic disable_error_code more effective than broad ignore flags

### Quality Gate Evolution
- **Coverage Thresholds**: 80% provides good quality assurance without excessive test burden
- **Multi-tool Integration**: Combining ruff (format/lint) + mypy (types) + pytest (testing) creates comprehensive quality system
- **CI/CD Preparation**: Pre-commit hooks essential for team development and automated deployment pipelines
- **Performance Impact**: Well-configured quality gates improve development speed by catching issues early
