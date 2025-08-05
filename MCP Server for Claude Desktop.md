# How to Create an MCP Server for Claude Desktop: A Python Developer's Guide

## Overview

The Model Context Protocol (MCP) is an open standard that enables Claude Desktop to connect to external tools and services. This guide will walk you through creating a custom MCP server using Python and the FastMCP framework, then integrating it with Claude Desktop.[^1]

## Prerequisites

- Python 3.10 or higher[^2]
- Claude Desktop application installed[^3]
- Basic understanding of Python decorators[^4]


## Installation and Setup

### 1. Install Required Tools

First, install the UV package manager (recommended for MCP development):

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Or using pip
pip install uv
```


### 2. Create Your Project

```bash
mkdir my-mcp-server
cd my-mcp-server
uv init
```


### 3. Install FastMCP

```bash
uv add fastmcp
```


## Building Your MCP Server

### Basic Server Structure

Create a file called `server.py` with the following basic structure:[^5]

```python
from fastmcp import FastMCP

# Create server instance with a descriptive name
mcp = FastMCP("My Custom Tool Server")

@mcp.tool
def add_numbers(a: int, b: int) -> int:
    """Add two numbers together."""
    return a + b

@mcp.resource("config://settings")
def get_config() -> dict:
    """Get application configuration."""
    return {
        "version": "1.0",
        "author": "Your Name",
        "description": "Custom MCP server"
    }

if __name__ == "__main__":
    mcp.run()
```


### Understanding MCP Components

MCP servers can expose three types of components:[^6]

**Tools**: Functions that perform actions or computations (like API calls)[^7]
**Resources**: Read-only data endpoints that provide context[^8]
**Prompts**: Reusable templates for LLM interactions[^5]

### Creating Tools

Tools are Python functions decorated with `@mcp.tool`. The decorator automatically:

- Uses the function name as the tool name[^7]
- Extracts the docstring as the tool description[^7]
- Generates parameter schemas from type hints[^7]

```python
@mcp.tool
def search_files(query: str, file_type: str = "txt") -> list[dict]:
    """Search for files matching the query."""
    # Your implementation here
    return [
        {"name": "example.txt", "path": "/path/to/file", "size": 1024}
    ]

@mcp.tool
def get_weather(city: str, units: str = "celsius") -> dict:
    """Get current weather for a city."""
    # Simulate weather API call
    return {
        "city": city,
        "temperature": 22,
        "condition": "sunny",
        "units": units
    }
```


### Adding Resources

Resources provide data that can be loaded into Claude's context:[^8]

```python
@mcp.resource("data://users")
def get_users() -> list[dict]:
    """Get list of all users."""
    return [
        {"id": 1, "name": "Alice", "role": "admin"},
        {"id": 2, "name": "Bob", "role": "user"}
    ]

# Dynamic resources with parameters
@mcp.resource("user://{user_id}/profile")
def get_user_profile(user_id: str) -> dict:
    """Get user profile by ID."""
    return {
        "id": user_id,
        "name": f"User {user_id}",
        "email": f"user{user_id}@example.com"
    }
```


### Creating Prompts

Prompts are reusable templates for interactions:[^5]

```python
from fastmcp.prompts import base

@mcp.prompt(title="Code Review")
def review_code(code: str, language: str = "python") -> str:
    """Generate a code review prompt."""
    return f"""Please review this {language} code:

```

{code}

```

Focus on:
- Code quality and style
- Potential bugs or issues  
- Performance improvements
- Best practices
"""
```


## Testing Your Server

### Using MCP Development Inspector

The easiest way to test your server is using the built-in inspector:[^5]

```bash
# Start server in development mode
mcp dev server.py
```

This opens a web interface at `http://localhost:6274/` where you can test all your tools, resources, and prompts.[^5]

### Using a Python Client

Create a test client to programmatically test your server:[^5]

```python
import asyncio
from fastmcp import Client

async def test_server():
    client = Client("server.py")
    
    async with client:
        # Test a tool
        result = await client.call_tool("add_numbers", {"a": 5, "b": 3})
        print(f"Tool result: {result}")
        
        # Test a resource
        config = await client.read_resource("config://settings")
        print(f"Resource: {config}")

if __name__ == "__main__":
    asyncio.run(test_server())
```


## Integrating with Claude Desktop

### 1. Locate Configuration File

The Claude Desktop configuration file is located at:[^9]

- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%\Claude\claude_desktop_config.json`


### 2. Configure Your Server

Add your server to the configuration file:[^3]

```json
{
  "mcpServers": {
    "my-custom-server": {
      "command": "uv",
      "args": [
        "--directory",
        "/absolute/path/to/your/project",
        "run",
        "server.py"
      ],
      "env": {
        "API_KEY": "your-api-key-if-needed"
      }
    }
  }
}
```

**Important**: Use the full absolute path to your project directory. You can find the full path to `uv` using `which uv` on macOS/Linux or `where uv` on Windows.[^3]

### 3. Alternative Configuration Methods

You can also use FastMCP's built-in configuration generator:[^10]

```bash
# Generate standard MCP JSON configuration
fastmcp install mcp-json server.py --name "My Custom Server"
```

This generates the proper configuration format that you can copy into Claude Desktop's config file.[^10]

### 4. Restart Claude Desktop

After updating the configuration:

1. Save the config file
2. Completely restart Claude Desktop (quit and reopen)[^11]
3. Look for the hammer icon in the chat interface, indicating MCP tools are available[^3]

## Advanced Features

### Async Tools

For operations that might take time (API calls, file operations), use async functions:

```python
import asyncio
import httpx

@mcp.tool
async def fetch_url(url: str) -> dict:
    """Fetch content from a URL."""
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        return {
            "status": response.status_code,
            "content": response.text[:500],  # First 500 chars
            "headers": dict(response.headers)
        }
```


### Environment Variables

Use environment variables for sensitive data like API keys:

```python
import os

@mcp.tool
def call_external_api(query: str) -> dict:
    """Call external API with authentication."""
    api_key = os.getenv("API_KEY")
    if not api_key:
        return {"error": "API_KEY not configured"}
    
    # Your API call implementation
    return {"result": f"API response for: {query}"}
```


### Error Handling

Implement proper error handling in your tools:

```python
@mcp.tool
def divide_numbers(a: float, b: float) -> dict:
    """Divide two numbers with error handling."""
    try:
        if b == 0:
            return {"error": "Cannot divide by zero"}
        result = a / b
        return {"result": result}
    except Exception as e:
        return {"error": f"Calculation failed: {str(e)}"}
```


## Troubleshooting

### Common Issues

**Server not appearing in Claude Desktop**:[^3]

- Verify the JSON configuration syntax is correct
- Check that the file path is absolute, not relative
- Ensure UV is in your system PATH or use the full path
- Restart Claude Desktop completely

**Tools not working**:[^12]

- Check that functions have proper type hints
- Verify docstrings are present (used as tool descriptions)
- Avoid using `*args` or `**kwargs` in tool functions

**Connection errors**:[^9]

- Ensure the server file is executable
- Check that all dependencies are installed in the project environment
- Verify environment variables are properly set


### Testing Connection

You can test if your server is properly configured by checking Claude Desktop's developer settings:[^9]

1. Open Claude Desktop → Settings → Developer
2. Look for your server in the MCP Clients section
3. Status should show "running"

## Best Practices

### Security Considerations

- Never hardcode API keys or sensitive data in your server code
- Use environment variables for configuration[^5]
- Validate all input parameters in your tools
- Consider rate limiting for expensive operations


### Performance Tips

- Use async functions for I/O operations[^2]
- Implement caching for frequently accessed resources
- Keep tool responses concise and relevant
- Use proper error handling to prevent server crashes


### Code Organization

For larger servers, organize your code into modules:

```python
# server.py
from fastmcp import FastMCP
from tools.file_operations import setup_file_tools
from tools.api_clients import setup_api_tools
from resources.data_providers import setup_data_resources

mcp = FastMCP("My Advanced Server")

# Register tools from different modules
setup_file_tools(mcp)
setup_api_tools(mcp)
setup_data_resources(mcp)

if __name__ == "__main__":
    mcp.run()
```

