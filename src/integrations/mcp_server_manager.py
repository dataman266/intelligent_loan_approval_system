"""MCP Server Manager - Process spawning and lifecycle management"""

import os
import sys
import json
import logging
import subprocess
import time
import threading
from typing import Dict, Optional, Any
from pathlib import Path
import atexit

logger = logging.getLogger(__name__)


class MCPServerConnection:
    """Manages connection to a single MCP server via stdio."""

    def __init__(self, server_name: str, process: subprocess.Popen):
        self.server_name = server_name
        self.process = process
        self.last_used = time.time()
        self.message_id = 0
        self.lock = threading.Lock()
        self.ready = False

    def send_request(self, method: str, params: Dict = None) -> Dict[str, Any]:
        """Send a JSON-RPC request to the server.

        Args:
            method: JSON-RPC method name
            params: Method parameters

        Returns:
            Parsed JSON-RPC response
        """
        self.message_id += 1
        request = {
            "jsonrpc": "2.0",
            "id": self.message_id,
            "method": method,
            "params": params or {}
        }

        try:
            with self.lock:
                # Write request
                request_json = json.dumps(request)
                self.process.stdin.write((request_json + "\n").encode("utf-8"))
                self.process.stdin.flush()

                # Read response (with timeout)
                start_time = time.time()
                timeout = 10
                response_lines = []
                brace_count = 0
                in_json = False

                while time.time() - start_time < timeout:
                    try:
                        line = self.process.stdout.readline()
                        if not line:
                            if in_json:
                                break
                            time.sleep(0.01)
                            continue

                        line_str = line.decode("utf-8").strip()
                        if not line_str:
                            continue

                        response_lines.append(line_str)
                        in_json = True

                        # Simple brace counting to detect complete JSON
                        for char in line_str:
                            if char == "{":
                                brace_count += 1
                            elif char == "}":
                                brace_count -= 1

                        # If we have a complete JSON object, try to parse
                        if in_json and brace_count == 0:
                            response_str = "".join(response_lines)
                            try:
                                return json.loads(response_str)
                            except json.JSONDecodeError:
                                continue

                    except (IOError, OSError):
                        break

                if response_lines:
                    response_str = "".join(response_lines)
                    return json.loads(response_str)
                else:
                    raise TimeoutError(f"No response from {self.server_name} within {timeout}s")

        except Exception as e:
            logger.error(f"Error communicating with {self.server_name}: {e}")
            raise

    def call_tool(self, tool_name: str, arguments: Dict) -> str:
        """Call a tool on the server.

        Args:
            tool_name: Name of tool to call
            arguments: Tool arguments

        Returns:
            Tool result as string
        """
        response = self.send_request("tools/call", {
            "name": tool_name,
            "arguments": arguments
        })

        if "error" in response:
            error = response["error"]
            raise RuntimeError(f"Tool call error: {error.get('message', str(error))}")

        result = response.get("result", {})

        # Extract content from MCP response
        if isinstance(result, dict) and "content" in result:
            content = result["content"]
            if isinstance(content, list) and len(content) > 0:
                item = content[0]
                if isinstance(item, dict) and "text" in item:
                    return item["text"]

        return json.dumps(result)

    def is_alive(self) -> bool:
        """Check if server process is still running."""
        return self.process.poll() is None

    def stop(self):
        """Stop the server process."""
        if self.is_alive():
            try:
                self.process.terminate()
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()


class MCPServerManager:
    """Manages lifecycle of MCP server processes."""

    # MCP server definitions
    SERVERS = {
        "applicant-db-mcp": {
            "script": "dist/database/applicant-db-mcp.js",
            "description": "Loan application database operations"
        },
        "mysql-mcp": {
            "script": "dist/database/mysql-mcp.js",
            "description": "General MySQL operations"
        },
        "risk-rules-db-mcp": {
            "script": "dist/services/risk-rules-db-mcp.js",
            "description": "Risk assessment rules and thresholds"
        },
        "decision-synthesis-mcp": {
            "script": "dist/services/decision-synthesis-mcp.js",
            "description": "Loan decision synthesis and policies"
        },
        "notification-system-mcp": {
            "script": "dist/services/notification-system-mcp.js",
            "description": "Compliance notifications and case management"
        }
    }

    def __init__(self, mcp_base_dir: Optional[str] = None):
        """Initialize MCP Server Manager.

        Args:
            mcp_base_dir: Base directory for MCP servers
        """
        if mcp_base_dir is None:
            # Determine MCP servers directory
            project_root = Path(__file__).parent.parent.parent
            mcp_base_dir = str(project_root / "mcp-servers")

        self.mcp_base_dir = mcp_base_dir
        self.connections: Dict[str, MCPServerConnection] = {}
        self.started_servers = []
        self.lock = threading.Lock()

        # Register cleanup on exit
        atexit.register(self.stop_all)

    def start_server(self, server_name: str) -> MCPServerConnection:
        """Start a single MCP server.

        Args:
            server_name: Name of server to start

        Returns:
            MCPServerConnection instance

        Raises:
            ValueError: If server not found
            RuntimeError: If server fails to start
        """
        if server_name not in self.SERVERS:
            raise ValueError(f"Unknown MCP server: {server_name}")

        if server_name in self.connections:
            conn = self.connections[server_name]
            if conn.is_alive():
                return conn

        server_config = self.SERVERS[server_name]
        script_path = os.path.join(self.mcp_base_dir, server_config["script"])

        if not os.path.exists(script_path):
            raise RuntimeError(f"MCP server script not found: {script_path}")

        logger.info(f"Starting {server_name} at {script_path}")

        try:
            process = subprocess.Popen(
                ["node", script_path],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=self.mcp_base_dir,
                env={**os.environ, "NODE_ENV": "production"}
            )

            # Give server time to initialize
            time.sleep(0.5)

            if process.poll() is not None:
                stdout, stderr = process.communicate()
                raise RuntimeError(
                    f"Server process exited immediately. "
                    f"stdout: {stdout.decode()}, stderr: {stderr.decode()}"
                )

            conn = MCPServerConnection(server_name, process)
            self.connections[server_name] = conn
            self.started_servers.append(server_name)

            logger.info(f"✓ {server_name} started successfully (PID: {process.pid})")
            return conn

        except Exception as e:
            logger.error(f"Failed to start {server_name}: {e}")
            raise

    def start_all(self) -> Dict[str, MCPServerConnection]:
        """Start all MCP servers.

        Returns:
            Dictionary mapping server names to connections
        """
        logger.info(f"Starting {len(self.SERVERS)} MCP servers...")

        for server_name in self.SERVERS:
            try:
                self.start_server(server_name)
            except Exception as e:
                logger.error(f"Failed to start {server_name}: {e}")
                # Continue with other servers

        logger.info(f"Started {len(self.started_servers)}/{len(self.SERVERS)} MCP servers")
        return self.connections

    def get_connection(self, server_name: str) -> MCPServerConnection:
        """Get connection to a server, starting if needed.

        Args:
            server_name: Name of server

        Returns:
            MCPServerConnection instance
        """
        with self.lock:
            if server_name not in self.connections:
                return self.start_server(server_name)

            conn = self.connections[server_name]
            if not conn.is_alive():
                logger.warning(f"{server_name} is not alive, restarting...")
                return self.start_server(server_name)

            return conn

    def is_server_ready(self, server_name: str) -> bool:
        """Check if server is ready and responding.

        Args:
            server_name: Name of server

        Returns:
            True if server is ready
        """
        try:
            conn = self.get_connection(server_name)
            # Try to list tools to verify server is responsive
            response = conn.send_request("tools/list")
            return "result" in response
        except Exception as e:
            logger.warning(f"Server {server_name} not ready: {e}")
            return False

    def health_check(self) -> Dict[str, bool]:
        """Check health of all started servers.

        Returns:
            Dictionary mapping server names to health status
        """
        status = {}
        for server_name in self.started_servers:
            status[server_name] = self.is_server_ready(server_name)
        return status

    def stop_server(self, server_name: str):
        """Stop a single MCP server.

        Args:
            server_name: Name of server to stop
        """
        if server_name in self.connections:
            conn = self.connections[server_name]
            if conn.is_alive():
                logger.info(f"Stopping {server_name}...")
                conn.stop()
            del self.connections[server_name]

    def stop_all(self):
        """Stop all MCP servers."""
        logger.info("Stopping all MCP servers...")
        for server_name in list(self.connections.keys()):
            self.stop_server(server_name)
        logger.info("All MCP servers stopped")


# Global MCP manager instance
_mcp_manager: Optional[MCPServerManager] = None


def get_mcp_manager(mcp_base_dir: Optional[str] = None) -> MCPServerManager:
    """Get or create global MCP manager instance.

    Args:
        mcp_base_dir: Base directory for MCP servers (used on first call)

    Returns:
        Global MCPServerManager instance
    """
    global _mcp_manager
    if _mcp_manager is None:
        _mcp_manager = MCPServerManager(mcp_base_dir)
    return _mcp_manager
