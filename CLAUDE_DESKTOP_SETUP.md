# Claude Desktop Setup Guide

This guide will help you integrate the Qwen Image MCP server with Claude Desktop to enable image generation capabilities.

## Prerequisites

1. **Claude Desktop** installed on your system
2. **Python 3.12+** with uv package manager
3. **Qwen Image MCP** server installed and working

## Installation

1. Clone and install the Qwen Image MCP server:
```bash
git clone <repository-url>
cd qwen_image_mcp
make install
```

2. Test the server works:
```bash
uv run python src/qwen_image_mcp/server.py
```
You should see the FastMCP banner and server initialization messages.

## ⚠️ First Run Setup

**Important**: The first time you generate an image will involve downloading the Qwen-Image model from Hugging Face, which may take 5-15 minutes depending on your internet connection.

### What Happens on First Run:
- **Model Download**: Qwen-Image model (~3-4 GB) downloads automatically from Hugging Face
- **Dependency Loading**: The `transformers` library loads additional model components
- **Model Caching**: Models are cached locally (typically in `~/.cache/huggingface/`)
- **Initial Generation**: First image generation may take 2-3 minutes

### Storage Requirements:
- **Minimum**: 5 GB free space for model caching
- **Recommended**: 10+ GB for optimal performance and model variants
- **Location**: Models cached in `~/.cache/huggingface/hub/`

### Network Requirements:
- **Internet Connection**: Required for initial model download only
- **Bandwidth**: Broadband recommended for reasonable download times
- **Offline Use**: After initial setup, works completely offline

### First Run Checklist:
- ✅ Stable internet connection
- ✅ Sufficient storage space (5+ GB)
- ✅ Allow 15+ minutes for complete setup
- ✅ Monitor first generation attempt for download progress

## Claude Desktop Configuration

### Step 1: Locate Configuration File

Find your Claude Desktop configuration file:
- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

### Step 2: Add MCP Server Configuration

Add this configuration to your `claude_desktop_config.json` file:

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
      ],
      "env": {
        "OUTPUT_DIR": "/path/to/your/preferred/output/directory"
      }
    }
  }
}
```

**Important**: Replace `/absolute/path/to/qwen_image_mcp` with the full absolute path to your project directory.

### Step 3: Find Your Project Path

To get the absolute path to your project:

```bash
# On macOS/Linux
pwd

# On Windows
cd
```

### Step 4: Restart Claude Desktop

1. Completely quit Claude Desktop
2. Restart the application
3. Look for the hammer (🔨) icon in the chat interface - this indicates MCP tools are available

## Usage

Once configured, you can generate images by asking Claude to create them. The server provides the following tool:

### `generate_image` Tool

**Basic Usage:**
```
Generate an image of a serene mountain landscape
```

**Advanced Usage with Parameters:**
```
Generate an image with these specifications:
- Prompt: "A futuristic city at sunset with flying cars"
- Aspect ratio: 16:9
- Quality: High (75 inference steps)
- Seed: 42 (for reproducible results)
```

### Available Parameters

- **aspect_ratio**: Choose from `1:1`, `16:9`, `9:16`, `4:3`, `3:4`
- **inference_steps**: 20-100 (higher = better quality, slower)
- **cfg_scale**: 3.0-7.0 (higher = more prompt adherence) 
- **seed**: Integer for reproducible results
- **quality_prompt_lang**: `en` or `zh` for language-specific enhancement
- **negative_prompt**: Describe what to avoid in the image

### Output

Generated images are saved to your configured output directory (default: `outputs/` in the project folder) with:
- Unique timestamped filenames
- Metadata files (`.json`) containing generation parameters
- High-quality PNG format

## Troubleshooting

### Server Not Appearing
- Verify JSON syntax in configuration file
- Ensure file path is absolute, not relative
- Check that `uv` is in your system PATH
- Restart Claude Desktop completely

### Generation Errors
- **CUDA out of memory**: Server automatically falls back to CPU
- **Model loading fails**: Check internet connection for first-time model download
- **Missing transformers dependency**: Run `uv sync` to ensure all dependencies installed
- **"QwenImagePipeline not available"**: Requires development diffusers from git (already configured)
- **Permission errors**: Ensure output directory is writable
- **Hugging Face cache issues**: Clear cache with `rm -rf ~/.cache/huggingface/` and retry

### Performance Tips
- First generation may take longer (model download)
- CUDA/GPU will be used automatically if available
- CPU generation is slower but works on all systems
- Reduce inference steps (20-30) for faster generation

### Checking Server Status
You can verify the server is working by looking at the server configuration:
```
Show me the current server configuration
```

This will display device information, supported aspect ratios, and other settings.

## Advanced Configuration

### Custom Output Directory
Set a custom output directory via environment variable:
```json
{
  "mcpServers": {
    "qwen-image": {
      "command": "uv",
      "args": ["--directory", "/path/to/qwen_image_mcp", "run", "python", "src/qwen_image_mcp/server.py"],
      "env": {
        "OUTPUT_DIR": "/Users/yourname/Pictures/AI_Generated",
        "LOG_LEVEL": "DEBUG"
      }
    }
  }
}
```

### Environment Variables
- `OUTPUT_DIR`: Custom output directory for generated images
- `LOG_LEVEL`: Logging verbosity (DEBUG, INFO, WARNING, ERROR)
- `DEVICE`: Force device selection (auto, cuda, cpu)
- `MODEL_NAME`: Use different Qwen model variant

## Support

If you encounter issues:
1. Check the Claude Desktop developer settings for server status
2. Look at server logs for error messages  
3. Verify all prerequisites are installed
4. Test the server independently before integrating with Claude Desktop