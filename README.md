# Qwen Image MCP

A Model Context Protocol (MCP) server that enables Claude Desktop to generate images using the Qwen-Image vision-language model. Built with FastMCP for rapid development and featuring comprehensive error handling with CUDA→CPU fallback.

## ✨ Features

- **Image Generation**: High-quality image generation using Qwen-Image model
- **Claude Desktop Integration**: Seamless integration with Claude Desktop via MCP protocol
- **Multiple Aspect Ratios**: Support for 1:1, 16:9, 9:16, 4:3, and 3:4 aspect ratios
- **Quality Enhancement**: Built-in English and Chinese quality prompts
- **Device Flexibility**: Automatic CUDA detection with CPU fallback
- **Parameter Control**: Fine-tune inference steps, CFG scale, and random seeds
- **Comprehensive Testing**: 81% test coverage with mocked ML models

## 📦 Dependencies

This project integrates multiple ML and web technologies:

- **Core MCP**: FastMCP 2.11+ for rapid MCP server development
- **ML Stack**: PyTorch 2.7+, Diffusers (dev branch), Transformers 4.54+
- **Image Pipeline**: QwenImagePipeline (requires development diffusers from git)
- **Configuration**: Pydantic Settings for type-safe environment management
- **Async Runtime**: Built on asyncio for non-blocking operations

### Why Transformers?
The `transformers` library is a transitive dependency of QwenImagePipeline - while our code only imports from `diffusers`, the Qwen-Image model internally requires Transformers for tokenization and model components.

## 🚀 Quick Start

### Installation

This project uses [uv](https://docs.astral.sh/uv/) for dependency management.

```bash
# Clone and install
git clone <repository-url>
cd qwen_image_mcp
make install
```

### ⚠️ First Run Setup
**Important**: First image generation downloads ~3-4 GB Qwen-Image model from Hugging Face (5-15 minutes). Ensure you have:
- Stable internet connection  
- 5+ GB free storage space
- Allow extra time for initial setup

### Claude Desktop Setup

1. **Configure Claude Desktop** - Add to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "qwen-image": {
      "command": "uv",
      "args": [
        "--directory",
        "/absolute/path/to/qwen_image_mcp",
        "run",
        "python",
        "src/qwen_image_mcp/server.py"
      ]
    }
  }
}
```

2. **Restart Claude Desktop** and look for the 🔨 hammer icon

3. **Generate Images** by asking Claude to create them!

### Basic Usage

Once integrated with Claude Desktop, you can generate images like:

```
Generate a serene mountain landscape at sunset
```

Or with advanced parameters:
```
Generate an image with these specifications:
- Prompt: "A futuristic city with flying cars"
- Aspect ratio: 16:9
- High quality (75 inference steps)
- Seed: 42 for reproducible results
```

## 🛠️ Development

```bash
# Install with development dependencies
make install

# Run tests with coverage
make test

# Format and lint code
make format

# Type checking
make mypy

# Run single test file
uv run pytest tests/unit/test_core.py -v

# Watch mode for continuous testing
make test-watch
```

## 📋 Available Parameters

- **aspect_ratio**: `1:1`, `16:9`, `9:16`, `4:3`, `3:4`
- **inference_steps**: 20-100 (higher = better quality, slower)
- **cfg_scale**: 3.0-7.0 (higher = more prompt adherence)
- **seed**: Integer for reproducible results
- **quality_prompt_lang**: `en` or `zh` for language-specific enhancement
- **negative_prompt**: Describe what to avoid in the image

## 🏗️ Architecture

Built using modern Python patterns:
- **FastMCP**: Rapid MCP server development with built-in protocol compliance
- **Pydantic**: Runtime validation and automatic JSON schema generation
- **PyTorch/Diffusers**: Industry-standard ML model inference
- **Async/Await**: Non-blocking operations for better performance
- **Comprehensive Testing**: Unit and integration tests with ML model mocking

## 📁 Project Structure

```
qwen_image_mcp/
├── src/qwen_image_mcp/
│   ├── server.py           # Main MCP server with FastMCP
│   ├── image_service.py    # Qwen-Image integration with lazy loading
│   ├── config.py           # Pydantic settings with env var support
│   └── schemas/
│       └── image.py        # Request/response validation models
├── tests/
│   ├── unit/               # Unit tests with mocked ML models
│   └── integration/        # MCP server integration tests
├── CLAUDE_DESKTOP_SETUP.md # Complete setup guide
└── pyproject.toml          # Modern Python packaging
```

## License

This project is licensed under the MIT License.


## Author

**Paul Leitner** - paul.leitner89@gmail.com

---

*Created on 2025-08-05*
