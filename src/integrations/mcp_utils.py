"""MCP Protocol Utilities - JSON-RPC Communication"""

import json
import logging
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)


class JSONRPCError(Exception):
    """JSON-RPC Protocol Error"""
    pass


def create_tool_call_request(tool_name: str, arguments: Dict[str, Any]) -> str:
    """Create a JSON-RPC request for calling a tool.

    Args:
        tool_name: Name of the tool to call
        arguments: Tool arguments as dictionary

    Returns:
        JSON-RPC request string
    """
    request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": tool_name,
            "arguments": arguments
        }
    }
    return json.dumps(request)


def parse_tool_response(response_str: str) -> Dict[str, Any]:
    """Parse a JSON-RPC response from tool call.

    Args:
        response_str: JSON-RPC response string

    Returns:
        Parsed response dictionary

    Raises:
        JSONRPCError: If response indicates an error
    """
    try:
        response = json.loads(response_str)
    except json.JSONDecodeError as e:
        raise JSONRPCError(f"Failed to parse JSON response: {e}")

    if "error" in response and response["error"] is not None:
        error_msg = response["error"].get("message", "Unknown error")
        raise JSONRPCError(f"JSON-RPC Error: {error_msg}")

    if "result" not in response:
        raise JSONRPCError("Invalid JSON-RPC response: no result field")

    return response["result"]


def create_list_tools_request() -> str:
    """Create a JSON-RPC request to list available tools.

    Returns:
        JSON-RPC request string
    """
    request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/list"
    }
    return json.dumps(request)


def extract_tool_result(result: Dict[str, Any]) -> str:
    """Extract actual tool result from MCP response.

    Args:
        result: Parsed JSON-RPC result dict

    Returns:
        Tool result as string (usually JSON)
    """
    if "content" in result and isinstance(result["content"], list):
        if len(result["content"]) > 0:
            content = result["content"][0]
            if isinstance(content, dict) and "text" in content:
                return content["text"]

    return json.dumps(result)


def parse_tool_result_json(result_str: str) -> Dict[str, Any]:
    """Parse tool result as JSON.

    Args:
        result_str: Tool result string

    Returns:
        Parsed JSON dictionary
    """
    try:
        return json.loads(result_str)
    except json.JSONDecodeError:
        logger.warning(f"Could not parse tool result as JSON: {result_str}")
        return {"raw_result": result_str}
