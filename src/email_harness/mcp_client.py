"""Week 3: connect the agent to MCP tools (TODO 8 and optional TODO 9)."""

from .helpers import async_helpers


def list_tools(server_url):
    """Return the MCP server's tools as dictionaries."""
    result = async_helpers.run_async(
        async_helpers.async_list_tools(server_url)
    )
    tools = []

    # Keep only the fields needed to describe each tool to Gemini.
    for tool in result.tools:
        tools.append(
            {
                "name": tool.name,
                "description": tool.description or "",
                "input_schema": tool.input_schema or {
                    "type": "object",
                    "properties": {},
                },
            }
        )

    return tools


def call_tool(server_url, tool_name, arguments):
    """Call one MCP tool and return its structured result or an error."""
    # TODO 8: call the named MCP tool and return its result.
    # Hint 1: use async_helpers.run_async with async_helpers.async_call_tool,
    #         passing server_url, tool_name and arguments.
    # Hint 2: check result.is_error. The result content can have multiple
    #         blocks, so implement a way to join their text for the error.
    # Hint 3: prefer result.structured_content when it exists; otherwise join
    #         text content and return it as {"result": ...}. Return failures as
    #         {"error": ...}.
    result = async_helpers.run_async(
        async_helpers.async_call_tool(server_url, tool_name, arguments)
    )

    if not result.is_error and result.structured_content is not None:
        return result.structured_content

    parts = []
    for block in result.content:
        text = getattr(block, "text", None)
        if text:
            parts.append(text)
    message = "\n".join(parts)

    if result.is_error:
        return {"error": message or f"Tool '{tool_name}' failed."}
    return {"result": message}


def read_resource(server_url, resource_uri):
    """Read a text resource from an MCP server."""
    result = async_helpers.run_async(
        async_helpers.async_read_resource(server_url, resource_uri)
    )
    parts = []
    for block in result.contents:
        text = getattr(block, "text", None)
        if text:
            parts.append(text)
    if not parts:
        raise ValueError(f"Resource '{resource_uri}' did not return text.")
    return "\n".join(parts)


def get_prompt(server_url, prompt_name, arguments=None):
    """Get a prompt from an MCP server and join its text messages."""
    if arguments is None:
        arguments = {}
    result = async_helpers.run_async(
        async_helpers.async_get_prompt(server_url, prompt_name, arguments)
    )
    parts = []
    for message in result.messages:
        text = getattr(message.content, "text", None)
        if text:
            parts.append(text)
    if not parts:
        raise ValueError(f"Prompt '{prompt_name}' did not return text.")
    return "\n\n".join(parts)
