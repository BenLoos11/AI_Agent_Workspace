from mcp.server import MCPServer
from mcp.types import CallToolResult, ImageContent, TextContent 
from pathlib import Path
import json 
import agent 


mcp = MCPServer("local AI Agent tools")

def workspace_path(relative_path: str = ".") -> Path:
    """Resolve a path while restricting access to the agent workspace."""

    target = (agent.WORKSPACE / relative_path).resolve()

    if not target.is_relative_to(agent.WORKSPACE):
        raise PermissionError(
            "MCP file access is restricted to the agent workspace."
        )
    return target

@mcp.tool()

def get_agent_status() -> str:
    """Check the status of the local AI agent MCP server."""
    return "Local AI agent MCP server is running successfully"

@mcp.tool()

def get_mouse_position() -> str:
    """Get the current mouse cursor coordinates."""
    result = agent.get_mouse_position()
    return json.dumps(result, ensure_ascii=False, default=str)

@mcp.tool(structured_output = False)

def capture_screenshot() -> CallToolResult:
    """Capture the primary Windows display and return PNG image data."""
    try:
        result = agent.capture_screenshot()

        if "error" in result:
            return CallToolResult(
                content = [TextContent(type="text", text = result["error"])],
                isError=True
            )

        return CallToolResult(
            content = [
                ImageContent(
                    data = result["image_base64"],
                    mime_type = result["mime_type"]
                )
            ]
        )

    except Exception as exc:
        return CallToolResult(
            content = [
                TextContent(type="text", text = f"Screenshot failed: {exc}")
            ],
            isError = True
        )

@mcp.tool()

def list_windows() -> str:
    """List visible top-level Windows application windows."""
    result = agent.list_windows()
    return json.dumps(result, ensure_ascii=False, default = str)

@mcp.tool()

def get_active_window() -> str:
    """Get Information about the currently active Windows application."""
    result = agent.get_active_window()
    return json.dumps(result, ensure_ascii=False, default=str)

@mcp.tool()

def read_window_text(title: str) -> str:
    """Read text from a Windows application by matching its window title."""
    result = agent.read_window_text({"title": title})
    return json.dumps(result, ensure_ascii=False, default = str)

@mcp.tool()

def write_window_text(title: str, text:str, approval: str) -> str:
    """Append text to a Windows application document after explicit approval."""
    result = agent.write_window_text({
        "title": title,
        "text": text,
        "approval": approval
    })
    return json.dumps(result, ensure_ascii=False, default=str)

@mcp.tool()

def click_mouse(button: str = "left", approval: str = "NO") -> str:
    """Perform an approved left or right mouse click at the current cursor position."""
    result = agent.click_mouse({
        "button": button,
        "approval": approval
    })
    return json.dumps(result, ensure_ascii=False, default=str)

@mcp.tool()

def move_mouse(x:int, y:int, approval: str = "NO") -> str:
    """Move the Windows mouse cursor to approved screen coordinates."""
    result  = agent.move_mouse({
        "x": x, 
        "y": y,
        "approval": approval
    })
    return json.dumps(result, ensure_ascii=False, default=str)

@mcp.tool()

def press_key(key:str, approval:str = "NO") -> str:
    """Press one supported Windows keyboard key after approval."""
    result = agent.press_key({
        "key": key,
        "approval": approval
    })
    return json.dumps(result, ensure_ascii=False, default=str)

@mcp.tool()

def type_text(text:str, approval:str = "NO") -> str:
    """Type approved text into the active windows application."""
    result = agent.type_text({
        "text": text,
        "approval": approval
    })
    return json.dumps(result, ensure_ascii=False, default=str)

@mcp.tool()

def list_files(directory: str= ".") -> str:
    """List files and folders inside the agent workspace."""

    try:
        path = workspace_path(directory)
        result = agent.list_files(str(path))
        return json.dumps(result, ensure_ascii=False, default=str)
    except Exception as exc:
        return json.dumps({"error": str(exc)})

@mcp.tool()

def search_files(
    query: str, 
    directory: str = ".",
    max_results: int = 50
) -> str:
    """Search filenames inside the agent workspace."""
    try:
        path = workspace_path(directory)
        result = agent.search_files(
            query = query, 
            directory = str(path),
            max_results = max_results
        )
        return json.dumps(result, ensure_ascii=False, default=str)
    except Exception as exc:
        return json.dumps({"error": str(exc)})

@mcp.tool()

def read_file(filename: str) -> str:
    """Read a UTF-8 text file inside the agent workspace"""
    try:
        path = workspace_path(filename)
        result = agent.read_file(str(path))
        return json.dumps(result, ensure_ascii=False, default=str)
    except Exception as exc:
        return json.dumps({"error": str(exc)})

@mcp.tool()

def create_file(filename: str, content: str, approval: str = "") -> str:
    """Create a file inside the agent workspace"""
    try:
        path = workspace_path(filename)
        result = agent.create_file(filename = str(path), content = content, approval = approval if approval else None)
        return json.dumps(result, ensure_ascii=False, default=str)
    except Exception as exc:
        return json.dumps({"error": str(exc)})

@mcp.tool()

def edit_file(filename: str, content: str, approval: str = "") -> str:
    """edit an exisiting workspace file after approval and create a backup."""
    try:
        path = workspace_path(filename)
        result = agent.edit_file(
            filename = str(path.relative_to(agent.WORKSPACE)),
            content = content,
            approval = approval if approval else None 
        )
        return json.dumps(result, ensure_ascii=False, default=str)
    except Exception as exc:
        return json.dumps({"error": str(exc)})

@mcp.tool()

def load_memory() -> str:
    """Load all saved memories from the agent workspace."""
    try:
        result = agent.load_memory()
        return json.dumps(result, ensure_ascii=False, default=str)
    except Exception as exc:
        return json.dumps({"error": str(exc)})

@mcp.tool()

def save_memory(memory: str, approval: str = "") -> str:
    """Save a memory after explicit YES approval."""
    try:
        result = agent.save_memory(
            memory = memory,
            approval = approval if approval else None
        )
        return json.dumps(result, ensure_ascii=False, default=str)
    except Exception as exc:
        return json.dumps({"error": str(exc)})

@mcp.tool()

def search_memory(query: str) -> str:
    """Search saved memories using keyword matching"""
    try:
        result = agent.search_memory(query = query)
        return json.dumps(result, ensure_ascii=False, default=str)
    except Exception as exc:
        return json.dumps({"error": str(exc)})

if __name__ == "__main__":
    mcp.run()