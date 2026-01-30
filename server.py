#!/usr/bin/env python3
"""
MCP server for Freepik Image Upscaler (Magnific) API.

This server provides tools to upscale images using Freepik's Magnific AI upscaler,
which can enhance images up to 16x their original resolution with AI-guided detail enhancement.
"""

import asyncio
import base64
import os
from enum import Enum
from pathlib import Path
from typing import Literal

import httpx
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

# API Configuration
API_BASE_URL = "https://api.freepik.com/v1/ai/image-upscaler"
API_KEY_ENV = "FREEPIK_API_KEY"


class ScaleFactor(str, Enum):
    X2 = "2x"
    X4 = "4x"
    X8 = "8x"
    X16 = "16x"


class OptimizedFor(str, Enum):
    STANDARD = "standard"
    SOFT_PORTRAITS = "soft_portraits"
    HARD_PORTRAITS = "hard_portraits"
    ART_N_ILLUSTRATION = "art_n_illustration"
    VIDEOGAME_ASSETS = "videogame_assets"
    NATURE_N_LANDSCAPES = "nature_n_landscapes"
    FILMS_N_PHOTOGRAPHY = "films_n_photography"
    THREE_D_RENDERS = "3d_renders"
    SCIENCE_FICTION_N_HORROR = "science_fiction_n_horror"


class Engine(str, Enum):
    AUTOMATIC = "automatic"
    MAGNIFIC_ILLUSIO = "magnific_illusio"
    MAGNIFIC_SHARPY = "magnific_sharpy"
    MAGNIFIC_SPARKLE = "magnific_sparkle"


class TaskStatus(str, Enum):
    CREATED = "CREATED"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


def get_api_key() -> str:
    """Get the Freepik API key from environment variables."""
    api_key = os.environ.get(API_KEY_ENV)
    if not api_key:
        raise ValueError(
            f"Missing {API_KEY_ENV} environment variable. "
            "Please set your Freepik API key."
        )
    return api_key


def encode_image_to_base64(image_path: str) -> str:
    """Read an image file and encode it to base64."""
    path = Path(image_path)
    if not path.exists():
        raise FileNotFoundError(f"Image file not found: {image_path}")

    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


# Create the MCP server
server = Server("freepik-upscaler")


@server.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools for the Freepik Image Upscaler."""
    return [
        Tool(
            name="upscale_image",
            description="""Upscale an image using Freepik's Magnific AI upscaler.

This tool uses advanced AI to enhance images up to 16x their original resolution,
adding or inferring new detail guided by an optional prompt.

The upscaling is asynchronous - this tool returns a task_id that you can use
with get_upscale_status to check the result.

Parameters:
- image_base64: Base64-encoded image data (required)
- scale_factor: Upscale factor - "2x", "4x", "8x", or "16x" (default: "2x")
- optimized_for: Style optimization preset (default: "standard")
  Options: standard, soft_portraits, hard_portraits, art_n_illustration,
           videogame_assets, nature_n_landscapes, films_n_photography,
           3d_renders, science_fiction_n_horror
- prompt: Text prompt to guide the upscale process (optional)
- creativity: AI creativity level, -10 to 10 (default: 0)
- hdr: Detail/definition level, -10 to 10 (default: 0)
- resemblance: Resemblance to original, -10 to 10 (default: 0)
- fractality: Prompt strength per pixel, -10 to 10 (default: 0)
- engine: Magnific engine to use (default: "automatic")
  Options: automatic, magnific_illusio, magnific_sharpy, magnific_sparkle""",
            inputSchema={
                "type": "object",
                "properties": {
                    "image_base64": {
                        "type": "string",
                        "description": "Base64-encoded image data to upscale"
                    },
                    "scale_factor": {
                        "type": "string",
                        "enum": ["2x", "4x", "8x", "16x"],
                        "default": "2x",
                        "description": "Upscale factor"
                    },
                    "optimized_for": {
                        "type": "string",
                        "enum": [
                            "standard", "soft_portraits", "hard_portraits",
                            "art_n_illustration", "videogame_assets",
                            "nature_n_landscapes", "films_n_photography",
                            "3d_renders", "science_fiction_n_horror"
                        ],
                        "default": "standard",
                        "description": "Style optimization preset"
                    },
                    "prompt": {
                        "type": "string",
                        "description": "Text prompt to guide the upscale process"
                    },
                    "creativity": {
                        "type": "integer",
                        "minimum": -10,
                        "maximum": 10,
                        "default": 0,
                        "description": "AI creativity level (-10 to 10)"
                    },
                    "hdr": {
                        "type": "integer",
                        "minimum": -10,
                        "maximum": 10,
                        "default": 0,
                        "description": "Detail/definition level (-10 to 10)"
                    },
                    "resemblance": {
                        "type": "integer",
                        "minimum": -10,
                        "maximum": 10,
                        "default": 0,
                        "description": "Resemblance to original (-10 to 10)"
                    },
                    "fractality": {
                        "type": "integer",
                        "minimum": -10,
                        "maximum": 10,
                        "default": 0,
                        "description": "Prompt strength per pixel (-10 to 10)"
                    },
                    "engine": {
                        "type": "string",
                        "enum": ["automatic", "magnific_illusio", "magnific_sharpy", "magnific_sparkle"],
                        "default": "automatic",
                        "description": "Magnific engine to use"
                    }
                },
                "required": ["image_base64"]
            }
        ),
        Tool(
            name="upscale_image_from_file",
            description="""Upscale an image file using Freepik's Magnific AI upscaler.

This is a convenience tool that reads an image from a file path and upscales it.
See upscale_image for full parameter descriptions.

Parameters:
- image_path: Path to the image file (required)
- scale_factor: Upscale factor - "2x", "4x", "8x", or "16x" (default: "2x")
- optimized_for: Style optimization preset (default: "standard")
- prompt: Text prompt to guide the upscale process (optional)
- creativity: AI creativity level, -10 to 10 (default: 0)
- hdr: Detail/definition level, -10 to 10 (default: 0)
- resemblance: Resemblance to original, -10 to 10 (default: 0)
- fractality: Prompt strength per pixel, -10 to 10 (default: 0)
- engine: Magnific engine to use (default: "automatic")""",
            inputSchema={
                "type": "object",
                "properties": {
                    "image_path": {
                        "type": "string",
                        "description": "Path to the image file to upscale"
                    },
                    "scale_factor": {
                        "type": "string",
                        "enum": ["2x", "4x", "8x", "16x"],
                        "default": "2x",
                        "description": "Upscale factor"
                    },
                    "optimized_for": {
                        "type": "string",
                        "enum": [
                            "standard", "soft_portraits", "hard_portraits",
                            "art_n_illustration", "videogame_assets",
                            "nature_n_landscapes", "films_n_photography",
                            "3d_renders", "science_fiction_n_horror"
                        ],
                        "default": "standard",
                        "description": "Style optimization preset"
                    },
                    "prompt": {
                        "type": "string",
                        "description": "Text prompt to guide the upscale process"
                    },
                    "creativity": {
                        "type": "integer",
                        "minimum": -10,
                        "maximum": 10,
                        "default": 0,
                        "description": "AI creativity level (-10 to 10)"
                    },
                    "hdr": {
                        "type": "integer",
                        "minimum": -10,
                        "maximum": 10,
                        "default": 0,
                        "description": "Detail/definition level (-10 to 10)"
                    },
                    "resemblance": {
                        "type": "integer",
                        "minimum": -10,
                        "maximum": 10,
                        "default": 0,
                        "description": "Resemblance to original (-10 to 10)"
                    },
                    "fractality": {
                        "type": "integer",
                        "minimum": -10,
                        "maximum": 10,
                        "default": 0,
                        "description": "Prompt strength per pixel (-10 to 10)"
                    },
                    "engine": {
                        "type": "string",
                        "enum": ["automatic", "magnific_illusio", "magnific_sharpy", "magnific_sparkle"],
                        "default": "automatic",
                        "description": "Magnific engine to use"
                    }
                },
                "required": ["image_path"]
            }
        ),
        Tool(
            name="get_upscale_status",
            description="""Get the status of an upscaling task.

Use this tool to check the progress of an upscaling task started with upscale_image.
When the status is "COMPLETED", the response will include URLs to the upscaled images.

Parameters:
- task_id: The task ID returned from upscale_image (required)

Returns:
- task_id: The task identifier
- status: Current status (CREATED, IN_PROGRESS, COMPLETED, or FAILED)
- generated: List of URLs to the upscaled images (when COMPLETED)""",
            inputSchema={
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "string",
                        "description": "The task ID returned from upscale_image"
                    }
                },
                "required": ["task_id"]
            }
        ),
        Tool(
            name="upscale_and_wait",
            description="""Upscale an image and wait for the result.

This is a convenience tool that combines upscale_image and get_upscale_status,
polling until the task completes or times out.

Parameters:
- image_base64: Base64-encoded image data (required)
- scale_factor: Upscale factor - "2x", "4x", "8x", or "16x" (default: "2x")
- optimized_for: Style optimization preset (default: "standard")
- prompt: Text prompt to guide the upscale process (optional)
- creativity: AI creativity level, -10 to 10 (default: 0)
- hdr: Detail/definition level, -10 to 10 (default: 0)
- resemblance: Resemblance to original, -10 to 10 (default: 0)
- fractality: Prompt strength per pixel, -10 to 10 (default: 0)
- engine: Magnific engine to use (default: "automatic")
- poll_interval: Seconds between status checks (default: 5)
- max_wait: Maximum seconds to wait (default: 300)""",
            inputSchema={
                "type": "object",
                "properties": {
                    "image_base64": {
                        "type": "string",
                        "description": "Base64-encoded image data to upscale"
                    },
                    "scale_factor": {
                        "type": "string",
                        "enum": ["2x", "4x", "8x", "16x"],
                        "default": "2x",
                        "description": "Upscale factor"
                    },
                    "optimized_for": {
                        "type": "string",
                        "enum": [
                            "standard", "soft_portraits", "hard_portraits",
                            "art_n_illustration", "videogame_assets",
                            "nature_n_landscapes", "films_n_photography",
                            "3d_renders", "science_fiction_n_horror"
                        ],
                        "default": "standard",
                        "description": "Style optimization preset"
                    },
                    "prompt": {
                        "type": "string",
                        "description": "Text prompt to guide the upscale process"
                    },
                    "creativity": {
                        "type": "integer",
                        "minimum": -10,
                        "maximum": 10,
                        "default": 0,
                        "description": "AI creativity level (-10 to 10)"
                    },
                    "hdr": {
                        "type": "integer",
                        "minimum": -10,
                        "maximum": 10,
                        "default": 0,
                        "description": "Detail/definition level (-10 to 10)"
                    },
                    "resemblance": {
                        "type": "integer",
                        "minimum": -10,
                        "maximum": 10,
                        "default": 0,
                        "description": "Resemblance to original (-10 to 10)"
                    },
                    "fractality": {
                        "type": "integer",
                        "minimum": -10,
                        "maximum": 10,
                        "default": 0,
                        "description": "Prompt strength per pixel (-10 to 10)"
                    },
                    "engine": {
                        "type": "string",
                        "enum": ["automatic", "magnific_illusio", "magnific_sharpy", "magnific_sparkle"],
                        "default": "automatic",
                        "description": "Magnific engine to use"
                    },
                    "poll_interval": {
                        "type": "integer",
                        "default": 5,
                        "minimum": 1,
                        "maximum": 60,
                        "description": "Seconds between status checks"
                    },
                    "max_wait": {
                        "type": "integer",
                        "default": 300,
                        "minimum": 10,
                        "maximum": 600,
                        "description": "Maximum seconds to wait for completion"
                    }
                },
                "required": ["image_base64"]
            }
        )
    ]


async def call_upscale_api(
    image_base64: str,
    scale_factor: str = "2x",
    optimized_for: str = "standard",
    prompt: str | None = None,
    creativity: int = 0,
    hdr: int = 0,
    resemblance: int = 0,
    fractality: int = 0,
    engine: str = "automatic",
) -> dict:
    """Call the Freepik upscale API."""
    api_key = get_api_key()

    payload = {
        "image": image_base64,
        "scale_factor": scale_factor,
        "optimized_for": optimized_for,
        "creativity": creativity,
        "hdr": hdr,
        "resemblance": resemblance,
        "fractality": fractality,
        "engine": engine,
    }

    if prompt:
        payload["prompt"] = prompt

    async with httpx.AsyncClient() as client:
        response = await client.post(
            API_BASE_URL,
            headers={
                "Content-Type": "application/json",
                "x-freepik-api-key": api_key,
            },
            json=payload,
            timeout=60.0,
        )
        response.raise_for_status()
        return response.json()


async def get_task_status(task_id: str) -> dict:
    """Get the status of an upscaling task."""
    api_key = get_api_key()

    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{API_BASE_URL}/{task_id}",
            headers={"x-freepik-api-key": api_key},
            timeout=30.0,
        )
        response.raise_for_status()
        return response.json()


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle tool calls for the Freepik Image Upscaler."""
    try:
        if name == "upscale_image":
            result = await call_upscale_api(
                image_base64=arguments["image_base64"],
                scale_factor=arguments.get("scale_factor", "2x"),
                optimized_for=arguments.get("optimized_for", "standard"),
                prompt=arguments.get("prompt"),
                creativity=arguments.get("creativity", 0),
                hdr=arguments.get("hdr", 0),
                resemblance=arguments.get("resemblance", 0),
                fractality=arguments.get("fractality", 0),
                engine=arguments.get("engine", "automatic"),
            )
            data = result.get("data", {})
            return [TextContent(
                type="text",
                text=f"Upscale task created successfully!\n\n"
                     f"Task ID: {data.get('task_id')}\n"
                     f"Status: {data.get('status')}\n\n"
                     f"Use get_upscale_status with this task_id to check the result."
            )]

        elif name == "upscale_image_from_file":
            image_path = arguments["image_path"]
            image_base64 = encode_image_to_base64(image_path)

            result = await call_upscale_api(
                image_base64=image_base64,
                scale_factor=arguments.get("scale_factor", "2x"),
                optimized_for=arguments.get("optimized_for", "standard"),
                prompt=arguments.get("prompt"),
                creativity=arguments.get("creativity", 0),
                hdr=arguments.get("hdr", 0),
                resemblance=arguments.get("resemblance", 0),
                fractality=arguments.get("fractality", 0),
                engine=arguments.get("engine", "automatic"),
            )
            data = result.get("data", {})
            return [TextContent(
                type="text",
                text=f"Upscale task created for file: {image_path}\n\n"
                     f"Task ID: {data.get('task_id')}\n"
                     f"Status: {data.get('status')}\n\n"
                     f"Use get_upscale_status with this task_id to check the result."
            )]

        elif name == "get_upscale_status":
            task_id = arguments["task_id"]
            result = await get_task_status(task_id)
            data = result.get("data", {})

            status = data.get("status", "UNKNOWN")
            generated = data.get("generated", [])

            if status == "COMPLETED" and generated:
                urls = "\n".join(f"  - {url}" for url in generated)
                return [TextContent(
                    type="text",
                    text=f"Task ID: {task_id}\n"
                         f"Status: {status}\n\n"
                         f"Upscaled image URLs:\n{urls}"
                )]
            else:
                return [TextContent(
                    type="text",
                    text=f"Task ID: {task_id}\n"
                         f"Status: {status}\n\n"
                         f"The task is still processing. Please check again later."
                )]

        elif name == "upscale_and_wait":
            # Start the upscale task
            result = await call_upscale_api(
                image_base64=arguments["image_base64"],
                scale_factor=arguments.get("scale_factor", "2x"),
                optimized_for=arguments.get("optimized_for", "standard"),
                prompt=arguments.get("prompt"),
                creativity=arguments.get("creativity", 0),
                hdr=arguments.get("hdr", 0),
                resemblance=arguments.get("resemblance", 0),
                fractality=arguments.get("fractality", 0),
                engine=arguments.get("engine", "automatic"),
            )

            data = result.get("data", {})
            task_id = data.get("task_id")

            if not task_id:
                return [TextContent(
                    type="text",
                    text="Error: Failed to get task ID from API response."
                )]

            # Poll for completion
            poll_interval = arguments.get("poll_interval", 5)
            max_wait = arguments.get("max_wait", 300)
            elapsed = 0

            while elapsed < max_wait:
                await asyncio.sleep(poll_interval)
                elapsed += poll_interval

                status_result = await get_task_status(task_id)
                status_data = status_result.get("data", {})
                status = status_data.get("status", "UNKNOWN")

                if status == "COMPLETED":
                    generated = status_data.get("generated", [])
                    urls = "\n".join(f"  - {url}" for url in generated)
                    return [TextContent(
                        type="text",
                        text=f"Upscale completed successfully!\n\n"
                             f"Task ID: {task_id}\n"
                             f"Status: {status}\n\n"
                             f"Upscaled image URLs:\n{urls}"
                    )]
                elif status == "FAILED":
                    return [TextContent(
                        type="text",
                        text=f"Upscale task failed.\n\n"
                             f"Task ID: {task_id}\n"
                             f"Status: {status}"
                    )]

            # Timeout
            return [TextContent(
                type="text",
                text=f"Upscale task timed out after {max_wait} seconds.\n\n"
                     f"Task ID: {task_id}\n"
                     f"You can continue checking status with get_upscale_status."
            )]

        else:
            return [TextContent(
                type="text",
                text=f"Unknown tool: {name}"
            )]

    except httpx.HTTPStatusError as e:
        error_detail = ""
        try:
            error_detail = e.response.json()
        except Exception:
            error_detail = e.response.text
        return [TextContent(
            type="text",
            text=f"API Error: {e.response.status_code}\n{error_detail}"
        )]
    except ValueError as e:
        return [TextContent(
            type="text",
            text=f"Configuration Error: {str(e)}"
        )]
    except FileNotFoundError as e:
        return [TextContent(
            type="text",
            text=f"File Error: {str(e)}"
        )]
    except Exception as e:
        return [TextContent(
            type="text",
            text=f"Error: {str(e)}"
        )]


async def run_server():
    """Run the MCP server."""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options(),
        )


def main():
    """Main entry point."""
    asyncio.run(run_server())


if __name__ == "__main__":
    main()
