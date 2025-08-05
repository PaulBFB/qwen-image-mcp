# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Qwen Image MCP - A Model Context Protocol (MCP) server that enables Claude Desktop to generate images using the Qwen vision-language model. Uses FastMCP framework for server implementation and integrates PyTorch/Diffusers for image generation.

## Development Environment

### Quick Start
```bash
# Install project in development mode with all dependencies
make install

# Run single test file
uv run pytest tests/unit/test_core.py -v

# Run tests with coverage (80% minimum required)
make test

# Watch mode for continuous testing
make test-watch

# Format and lint code
make format

# Type check only
make mypy

# Check without fixing
make lint

# Build MCP server package
make build
```

### Key Dependencies
- **Python**: 3.12+ (required)
- **Package Manager**: uv (10-100x faster than pip)
- **Build Backend**: hatchling
- **MCP Framework**: FastMCP 2.11.1+ for server implementation
- **ML Stack**: PyTorch 2.7.1+, Diffusers 0.34.0+ for image generation
- **Config/Validation**: Pydantic 2.0+ with Settings for type-safe configuration

## Project Structure

```
qwen_image_mcp/
├── src/qwen_image_mcp/         # Main package (use this for imports)
│   ├── __init__.py
│   ├── config.py               # Pydantic Settings configuration
│   ├── schemas/                # Pydantic models and validation
│   └── utils/                  # Helper functions and logging
├── tests/
│   ├── unit/                   # Unit tests (fast, isolated)
│   ├── integration/            # Integration tests (slower, external deps)
│   └── fixtures/               # Test data and fixtures
└── project-management/memory/  # Claude Code session tracking
```

## Import Patterns

Always use absolute imports from the package root:
```python
# Correct
from qwen_image_mcp.config import Settings
from qwen_image_mcp.schemas.base import BaseModel
from qwen_image_mcp.utils.helpers import validate_input

# Incorrect
from config import Settings  # Relative import
import sys; sys.path.append...  # Path manipulation
```

## Memory System

@project-management/memory/active_context.md
@project-management/memory/session_history.md
@project-management/memory/learnings.md

## Development Workflow

1. **Session Start**: Check active_context.md for current priorities
2. **Planning**: Document approach before implementation
3. **Implementation**: Work incrementally with frequent validation
4. **Testing**: Write tests for new functionality (aim for 80% coverage)
5. **Quality Checks**: Run `make test format mypy` before marking complete
6. **Documentation**: Update memory files throughout session

## MCP Server Architecture

This project implements a Model Context Protocol server using FastMCP. Key architectural patterns:

### MCP Server Implementation
- **Server Framework**: FastMCP for rapid MCP server development
- **Protocol Compliance**: Follows MCP specification for tool/resource registration
- **Image Generation**: Integrates Qwen vision model via PyTorch/Diffusers pipeline
- **Configuration**: Environment-based settings via Pydantic Settings

### Core Components
- **config.py**: Centralized settings with environment variable support
- **schemas/**: Pydantic models for request/response validation
- **utils/**: Shared utilities including structured logging setup

## Code Standards

### Python Specific
- **Docstrings**: Write Google-style docstrings for all public functions
- **Type Hints**: Required for function signatures and complex variables
- **Error Handling**: Use specific exceptions, avoid bare except
- **Logging**: Use loguru with structured logging: `logger.info("Processing {count} items", count=len(items))`
- **Async/Await**: Use async patterns for MCP server operations

### Testing Requirements
- **Coverage Target**: 80% for all modified code (enforced by pytest-cov)
- **Test Organization**: Mirror src/ structure in tests/
- **Unit Tests**: Fast, isolated tests in tests/unit/ - mock PyTorch/model loading
- **Integration Tests**: End-to-end MCP server tests in tests/integration/
- **Fixtures**: Use pytest fixtures for reusable test data and mock models
- **Async Testing**: Use pytest-asyncio for testing MCP server endpoints

## Common Issues & Solutions

### Import Errors  
**Problem**: `ModuleNotFoundError` when running code  
**Solution**: Run `make install` to install package in editable mode

### PyTorch/CUDA Issues
**Problem**: CUDA out of memory or PyTorch import errors
**Solution**: Use CPU-only PyTorch for development, mock model loading in tests

### MCP Server Connection Issues
**Problem**: Claude Desktop can't connect to MCP server
**Solution**: Check server logs, verify FastMCP configuration and port settings

### Type Checking Errors
**Problem**: mypy reports import errors for ML libraries
**Solution**: Install type stubs or add `# type: ignore` for untyped ML dependencies

### Transitive Dependency Detection
**Problem**: Missing dependencies (like `transformers`) not caught by comprehensive test mocking
**Root Cause**: Extensive mocking in `conftest.py` prevents real dependency imports during testing
**Symptoms**: Tests pass but production code fails with import errors
**Solutions**: 
- Add integration tests that avoid mocking for dependency validation
- Use `import` statements in test files to verify dependencies exist
- Create "smoke tests" that actually instantiate real objects without full execution
- Consider partial mocking that preserves import chains

### Lazy Loading Testing Challenges
**Problem**: `_load_pipeline()` method only executes on first real usage, not during testing
**Impact**: Dependency issues and model loading errors not caught until production
**Testing Strategy**:
- Create integration tests that trigger lazy loading
- Test `_load_pipeline()` method explicitly with real dependencies
- Add startup validation that checks all required imports without full model loading

## Architecture Decisions

- **Why FastMCP?**: Rapid MCP server development with built-in protocol compliance
- **Why src/ layout?**: Prevents accidental imports, ensures testing against installed package  
- **Why uv?**: 10-100x faster than pip, unified tool for all package management
- **Why Pydantic?**: Runtime validation, automatic JSON schema generation, MCP message validation
- **Why PyTorch/Diffusers?**: Industry standard for ML model inference, extensive Qwen model support
