# AuthService MCP Server

MCP (Model Context Protocol) server for Claude Code integration with AuthService infrastructure.

## Features

Provides two tools for incident investigation:

### 1. `get_container_logs`
Retrieve Docker container logs for analyzing application behavior.

**Parameters:**
- `container_name` (required): Docker container name (e.g., `auth-service`)
- `tail` (optional): Number of log lines to retrieve (default: 100, max: 500)
- `since` (optional): Time filter for logs (ISO format or relative time)

**Returns:**
- `status`: "success" or "error"
- `logs`: Actual container log output
- `lines_returned`: Number of log lines returned

### 2. `execute_readonly_sql`
Execute safe, read-only SQL queries against the SQLite database.

**Parameters:**
- `query` (required): SELECT query to execute

**Returns:**
- `query_status`: "success", "error", or "rejected"
- `columns`: Column names from the query
- `rows`: Result rows (up to 100 per query)
- `row_count`: Number of rows returned

**Safety:**
- Only SELECT and EXPLAIN queries allowed
- INSERT, UPDATE, DELETE, DROP, ALTER prevented
- Database opened in read-only mode
- Statement chaining prevented

## Installation

```bash
pip install -r requirements.txt
```

## Running the Server

```bash
python3 homework-3/mcp-server/server.py
```

The server communicates via JSON-RPC over STDIN/STDOUT.

## Testing

```bash
# Test tool list
echo '{"jsonrpc":"2.0","id":1,"method":"list_tools","params":{}}' | python3 server.py

# Test SQL query
echo '{"jsonrpc":"2.0","id":2,"method":"call_tool","params":{"name":"execute_readonly_sql","arguments":{"query":"SELECT * FROM users"}}}' | python3 server.py

# Test Docker logs
echo '{"jsonrpc":"2.0","id":3,"method":"call_tool","params":{"name":"get_container_logs","arguments":{"container_name":"auth-service","tail":50}}}' | python3 server.py
```

## Claude Code Integration

Claude Code can discover and invoke this server using the MCP configuration in `.mcp.json`.

### Configuration in .mcp.json

```json
{
  "mcpServers": {
    "authservice": {
      "command": "python3",
      "args": ["homework-3/mcp-server/server.py"],
      "cwd": "/path/to/project"
    }
  }
}
```

After configuration, use `/mcp` command in Claude Code to list available tools.

## Implementation Details

**Language:** Python 3.6+  
**Protocol:** JSON-RPC 2.0  
**Transport:** STDIO  
**Database:** SQLite3 (read-only)  
**Docker:** Docker CLI  

## Security

- All SQL queries validated before execution
- Database accessed in read-only mode
- Docker container access restricted to known containers
- Log output size limited to prevent memory issues
- No secret exposure in responses
