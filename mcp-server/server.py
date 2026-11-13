#!/usr/bin/env python3
"""
MCP Server for AuthService Infrastructure Inspection

Provides tools via STDIO transport for Claude Code:
1. get_container_logs - Retrieve Docker container logs
2. execute_readonly_sql - Execute read-only SQL queries

Implements the Claude Model Context Protocol (MCP).
"""

import json
import re
import sqlite3
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, Optional


# Configuration
DATABASE_PATH = Path(__file__).parent.parent.parent / "database.sqlite"
ALLOWED_CONTAINERS = {"auth-service"}
MAX_LOG_LINES = 500
MAX_QUERY_ROWS = 100

# SQL safety patterns
DANGEROUS_PATTERNS = [
    r'\bINSERT\b',
    r'\bUPDATE\b',
    r'\bDELETE\b',
    r'\bDROP\b',
    r'\bALTER\b',
    r'\bTRUNCATE\b',
    r'\bCREATE\b',
    r'\bGRANT\b',
    r'\bREVOKE\b',
    r'\bVACUUM\b',
    r'\bATTACH\b',
    r'\bPRAGMA\b',
]


def validate_sql_query(query: str) -> None:
    """Validate that a SQL query is read-only."""
    query_upper = query.upper().strip()

    if not (query_upper.startswith('SELECT') or query_upper.startswith('EXPLAIN')):
        raise ValueError("Only SELECT and EXPLAIN queries are allowed")

    for pattern in DANGEROUS_PATTERNS:
        if re.search(pattern, query_upper):
            raise ValueError(f"Query contains forbidden keyword")

    query_trimmed = query.rstrip().rstrip(';')
    if ';' in query_trimmed:
        raise ValueError("Multiple SQL statements not allowed")


def get_container_logs(container_name: str, tail: int = 100, since: Optional[str] = None) -> Dict[str, Any]:
    """Retrieve logs from a Docker container."""
    if container_name not in ALLOWED_CONTAINERS:
        return {
            "container_name": container_name,
            "status": "error",
            "error": f"Container not allowed. Allowed: {list(ALLOWED_CONTAINERS)}"
        }

    tail = max(0, min(tail, MAX_LOG_LINES))

    try:
        cmd = ["docker", "logs", "--tail", str(tail)]
        if since:
            cmd.extend(["--since", since])
        cmd.append(container_name)

        result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)

        if result.returncode != 0:
            if "no such container" in result.stderr.lower():
                return {
                    "container_name": container_name,
                    "status": "error",
                    "error": f"Container '{container_name}' not found"
                }
            else:
                return {
                    "container_name": container_name,
                    "status": "error",
                    "error": f"Docker error: {result.stderr}"
                }

        return {
            "container_name": container_name,
            "status": "success",
            "logs": result.stdout,
            "lines_returned": len(result.stdout.splitlines()),
            "tail_limit": tail
        }

    except subprocess.TimeoutExpired:
        return {
            "container_name": container_name,
            "status": "error",
            "error": "Docker logs command timed out"
        }
    except Exception as e:
        return {
            "container_name": container_name,
            "status": "error",
            "error": f"Error retrieving logs: {str(e)}"
        }


def execute_readonly_sql(query: str) -> Dict[str, Any]:
    """Execute a read-only SQL query."""
    try:
        validate_sql_query(query)
    except ValueError as e:
        return {
            "query_status": "rejected",
            "error": str(e)
        }

    if not DATABASE_PATH.exists():
        return {
            "query_status": "error",
            "error": f"Database not found at {DATABASE_PATH}"
        }

    try:
        conn = sqlite3.connect(f"file:{DATABASE_PATH}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(query)
        rows = cursor.fetchmany(MAX_QUERY_ROWS)
        columns = [description[0] for description in cursor.description] if cursor.description else []
        formatted_rows = [dict(row) for row in rows]
        conn.close()

        return {
            "query_status": "success",
            "columns": columns,
            "rows": formatted_rows,
            "row_count": len(formatted_rows),
            "limit_reached": len(formatted_rows) >= MAX_QUERY_ROWS
        }

    except sqlite3.DatabaseError as e:
        return {
            "query_status": "error",
            "error": f"Database error: {str(e)}"
        }
    except Exception as e:
        return {
            "query_status": "error",
            "error": f"Error: {str(e)}"
        }


def handle_tool_call(tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
    """Handle incoming tool calls."""
    if tool_name == "get_container_logs":
        container_name = arguments.get("container_name")
        if not container_name:
            return {"error": "container_name is required"}
        tail = arguments.get("tail", 100)
        since = arguments.get("since")
        return get_container_logs(container_name, tail=tail, since=since)

    elif tool_name == "execute_readonly_sql":
        query = arguments.get("query")
        if not query:
            return {"error": "query is required"}
        return execute_readonly_sql(query)

    else:
        return {"error": f"Unknown tool: {tool_name}"}


def send_response(data: Dict[str, Any]) -> None:
    """Send JSON response to stdout."""
    print(json.dumps(data))
    sys.stdout.flush()


def main():
    """Main MCP server loop."""
    # Send tool definitions on startup
    tools_response = {
        "jsonrpc": "2.0",
        "method": "tool_list",
        "params": {
            "tools": [
                {
                    "name": "get_container_logs",
                    "description": "Retrieve logs from a Docker container for incident analysis",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "container_name": {
                                "type": "string",
                                "description": "Name of the Docker container (e.g., 'auth-service')"
                            },
                            "tail": {
                                "type": "integer",
                                "description": "Number of recent log lines (default 100, max 500)"
                            },
                            "since": {
                                "type": "string",
                                "description": "Optional time filter"
                            }
                        },
                        "required": ["container_name"]
                    }
                },
                {
                    "name": "execute_readonly_sql",
                    "description": "Execute read-only SQL queries against the application database",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "READ-ONLY SQL SELECT query"
                            }
                        },
                        "required": ["query"]
                    }
                }
            ]
        }
    }

    # Process JSON-RPC messages from stdin
    try:
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue

            try:
                message = json.loads(line)
                method = message.get("method")
                params = message.get("params", {})
                msg_id = message.get("id")

                if method == "call_tool":
                    tool_name = params.get("name")
                    arguments = params.get("arguments", {})
                    result = handle_tool_call(tool_name, arguments)

                    response = {
                        "jsonrpc": "2.0",
                        "id": msg_id,
                        "result": result
                    }

                elif method == "list_tools":
                    response = {
                        "jsonrpc": "2.0",
                        "id": msg_id,
                        "result": {
                            "tools": tools_response["params"]["tools"]
                        }
                    }

                else:
                    response = {
                        "jsonrpc": "2.0",
                        "id": msg_id,
                        "error": f"Unknown method: {method}"
                    }

                send_response(response)

            except json.JSONDecodeError:
                send_response({
                    "jsonrpc": "2.0",
                    "error": "Invalid JSON"
                })

    except KeyboardInterrupt:
        sys.exit(0)
    except Exception as e:
        send_response({
            "jsonrpc": "2.0",
            "error": f"Server error: {str(e)}"
        })
        sys.exit(1)


if __name__ == "__main__":
    main()
