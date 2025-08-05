# CLAUDE.md

This file provides guidance to Claude Code when working with code in this repository.

## Project Overview

Qwen Image MCP - A small MCP server to enable claude desktop to create images using qwen-image

## Development Environment

### Quick Start
```bash
# Install project in development mode
make install

# Run tests with coverage
make test

# Format and lint code
make format

# Type check
make mypy
```

### Tool Versions
- Python: 3.12
- Package Manager: uv (latest)
- Build Backend: hatchling

## Project Structure

```
qwen_image_mcp/
├── src/
│   └── qwen_image_mcp/    # Main package (use this for imports)
│       ├── __init__.py
│       ├── __main__.py         # CLI entry point
│       └── core/               # Core business logic
├── tests/                      # pytest test suite
├── docs/                       # Project documentation
├── scripts/                    # Utility scripts
└── project-management/         # Development tracking
    └── memory/                 # Claude Code memory files
```

## Import Patterns

Always use absolute imports from the package root:
```python
# Correct
from qwen_image_mcp.core import DataProcessor
from qwen_image_mcp.utils.helpers import validate_input

# Incorrect
from core import DataProcessor  # Relative import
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

## Code Standards

### Python Specific
- **Docstrings**: Write Google-style docstrings for all public functions
- **Type Hints**: Required for function signatures and complex variables
- **Error Handling**: Use specific exceptions, avoid bare except
- **Logging**: Use loguru with structured logging: `logger.info("Processing {count} items", count=len(items))`

### Testing Requirements
- **Coverage Target**: 80% for all modified code
- **Test Organization**: Mirror src/ structure in tests/
- **Fixtures**: Use pytest fixtures for reusable test data
- **Mocking**: Mock external API calls and file I/O in unit tests

## Common Issues & Solutions

### Import Errors
**Problem**: `ModuleNotFoundError` when running code
**Solution**: Run `make install` to install package in editable mode

### Type Checking Errors
**Problem**: mypy reports import errors
**Solution**: Ensure all dependencies have type stubs (`types-*` packages)

### Test Discovery
**Problem**: pytest can't find tests
**Solution**: Ensure `__init__.py` exists in test directories

## Architecture Decisions

- **Why src/ layout?**: Prevents accidental imports, ensures testing against installed package
- **Why uv?**: 10-100x faster than pip, unified tool for all package management
- **Why Pydantic?**: Runtime validation, automatic JSON schema generation, IDE support
- **Why loguru?**: Simpler than standard logging, structured logging support
