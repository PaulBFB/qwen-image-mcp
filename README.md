# Qwen Image MCP

A small MCP server to enable claude desktop to create images using qwen-image

## Installation

This project uses [uv](https://docs.astral.sh/uv/) for dependency management.

```bash
# Install the package in development mode
uv sync

# Or install from the current directory
uv add .
```

## Development

```bash
# Install with development dependencies
uv sync --extra dev

# Run tests
uv run pytest

# Run linting
uv run ruff check
uv run ruff format

# Run type checking
uv run mypy src
```

## Usage

```python
import qwen_image_mcp

# Add usage examples here
```

## Project Structure

```
qwen_image_mcp/
├── src/
│   └── qwen_image_mcp/
│       └── __init__.py
├── tests/
├── pyproject.toml
└── README.md
```

## License

This project is licensed under the MIT License.


## Author

**Paul Leitner** - paul.leitner89@gmail.com

---

*Created on 2025-08-05*
