# Freepik Image Upscaler MCP Server

An MCP (Model Context Protocol) server for the Freepik Image Upscaler (Magnific) API. This server enables AI assistants to upscale images using advanced AI algorithms that can enhance images up to 16x their original resolution.

## Features

- **AI-Powered Upscaling**: Uses Magnific technology to upscale images with intelligent detail enhancement
- **Multiple Scale Factors**: Support for 2x, 4x, 8x, and 16x upscaling
- **Style Presets**: Optimized settings for portraits, illustrations, landscapes, and more
- **Prompt-Guided Enhancement**: Use text prompts to guide the upscaling process
- **Fine-Tuned Controls**: Adjust creativity, HDR, resemblance, and fractality

## Installation

```bash
cd freepik-upscaler-mcp
pip install -e .
```

Or install dependencies directly:

```bash
pip install mcp httpx
```

## Configuration

### Environment Variable

Set your Freepik API key as an environment variable:

```bash
export FREEPIK_API_KEY="your-api-key-here"
```

### Getting an API Key

1. Sign up for a Freepik account at [freepik.com/api](https://www.freepik.com/api)
2. Visit the API dashboard at [freepik.com/developers/dashboard](https://www.freepik.com/developers/dashboard)
3. Generate a new API key

## Usage with Claude Desktop

Add to your Claude Desktop configuration (`~/.config/claude/claude_desktop_config.json` on Linux or `~/Library/Application Support/Claude/claude_desktop_config.json` on macOS):

```json
{
  "mcpServers": {
    "freepik-upscaler": {
      "command": "python",
      "args": ["/path/to/freepik-upscaler-mcp/server.py"],
      "env": {
        "FREEPIK_API_KEY": "your-api-key-here"
      }
    }
  }
}
```

Or if installed as a package:

```json
{
  "mcpServers": {
    "freepik-upscaler": {
      "command": "freepik-upscaler-mcp",
      "env": {
        "FREEPIK_API_KEY": "your-api-key-here"
      }
    }
  }
}
```

## Available Tools

### `upscale_image`

Upscale a base64-encoded image.

**Parameters:**
- `image_base64` (required): Base64-encoded image data
- `scale_factor`: "2x", "4x", "8x", or "16x" (default: "2x")
- `optimized_for`: Style preset (default: "standard")
  - `standard`
  - `soft_portraits`
  - `hard_portraits`
  - `art_n_illustration`
  - `videogame_assets`
  - `nature_n_landscapes`
  - `films_n_photography`
  - `3d_renders`
  - `science_fiction_n_horror`
- `prompt`: Text prompt to guide upscaling
- `creativity`: -10 to 10 (default: 0)
- `hdr`: -10 to 10 (default: 0)
- `resemblance`: -10 to 10 (default: 0)
- `fractality`: -10 to 10 (default: 0)
- `engine`: "automatic", "magnific_illusio", "magnific_sharpy", or "magnific_sparkle"

### `upscale_image_from_file`

Upscale an image from a file path. Same parameters as `upscale_image`, but uses `image_path` instead of `image_base64`.

### `get_upscale_status`

Check the status of an upscaling task.

**Parameters:**
- `task_id` (required): The task ID from `upscale_image`

**Returns:**
- `task_id`: Task identifier
- `status`: CREATED, IN_PROGRESS, COMPLETED, or FAILED
- `generated`: List of URLs to upscaled images (when COMPLETED)

### `upscale_and_wait`

Upscale an image and wait for completion. Combines `upscale_image` and polling `get_upscale_status`.

**Additional Parameters:**
- `poll_interval`: Seconds between status checks (default: 5)
- `max_wait`: Maximum seconds to wait (default: 300)

## Example Usage

Once configured, you can ask Claude to:

- "Upscale this image to 4x resolution"
- "Enhance this portrait with soft portrait optimization"
- "Upscale this landscape photo and enhance the nature details"
- "Check the status of upscale task abc-123"

## Pricing

The Freepik Image Upscaler pricing is based on output image area:

| Input Size | Output Size | Scale Factor | Price |
|------------|-------------|--------------|-------|
| 640x480    | 1280x960    | 2x           | €0.10 |
| 640x480    | 2560x1920   | 4x           | €0.20 |
| 640x480    | 5120x3840   | 8x           | €0.50 |
| 1280x720   | 2560x1440   | 2x           | €0.10 |
| 1280x720   | 5120x2880   | 4x           | €0.40 |
| 1920x1080  | 3840x2160   | 2x           | €0.20 |

## License

MIT
