# MySQL MCP Setup Guide

## Overview
This is a Model Context Protocol (MCP) server that enables Claude to interact with MySQL databases. It provides tools for executing queries, inspecting schemas, and managing transactions.

## Installation

1. **Install dependencies:**
   ```bash
   npm install -g tsx  # For running TypeScript directly
   npm install  # Install MCP SDK and mysql2
   ```

2. **Set up environment variables:**
   ```bash
   export DB_HOST=localhost
   export DB_PORT=3306
   export DB_USER=your_username
   export DB_PASSWORD=your_password
   export DB_NAME=your_database
   ```

   Or create a `.env` file:
   ```
   DB_HOST=localhost
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=password
   DB_NAME=test
   ```

## Running the MCP Server

```bash
# Using tsx (recommended for development)
tsx mysql-mcp.ts

# Or build and run with Node
npm run build
node mysql-mcp.js
```

## Integration with Claude Code

To use this MCP with Claude Code, add it to your `.claude/settings.json`:

```json
{
  "mcpServers": {
    "mysql": {
      "command": "tsx",
      "args": ["/path/to/mysql-mcp.ts"],
      "env": {
        "DB_HOST": "localhost",
        "DB_PORT": "3306",
        "DB_USER": "your_user",
        "DB_PASSWORD": "your_password",
        "DB_NAME": "your_database"
      }
    }
  }
}
```

## Available Tools

### 1. execute_sql
Execute arbitrary SQL queries against the database.

**Parameters:**
- `query` (string, required): The SQL query to execute
- `params` (array, optional): Parameterized query values for prepared statements

**Example:**
```
execute_sql(
  query: "SELECT * FROM users WHERE id = ?",
  params: [123]
)
```

### 2. get_schema
Retrieve database schema information.

**Parameters:**
- `database` (string, optional): Specific database name
- `table` (string, optional): Specific table name

**Examples:**
```
get_schema()                           # List all databases
get_schema(database: "mydb")          # List tables in database
get_schema(database: "mydb", table: "users")  # List columns in table
```

### 3. begin_transaction
Start a new database transaction. All subsequent SQL commands run within this transaction.

### 4. commit_transaction
Commit the current transaction, saving all changes.

### 5. rollback_transaction
Rollback the current transaction, discarding all changes.

## Transaction Example

```
1. begin_transaction()
2. execute_sql(query: "INSERT INTO users VALUES (...)")
3. execute_sql(query: "UPDATE accounts SET balance = balance - 100")
4. commit_transaction()  # or rollback_transaction() to undo
```

## Security Considerations

- **Environment Variables**: Sensitive credentials (passwords) should be stored in environment variables or a secure `.env` file, never hardcoded.
- **Parameterized Queries**: Always use parameterized queries with the `params` array to prevent SQL injection.
- **Connection Pooling**: The MCP maintains a connection pool for efficiency. Connections are automatically released after queries unless within an active transaction.
- **Transaction Safety**: Only one transaction can be active at a time per MCP instance.

## Error Handling

The MCP returns errors in a structured format. If a query fails, the response will include `isError: true` and the error message.

**Example error response:**
```json
{
  "content": [
    {
      "type": "text",
      "text": "Error: Access denied for user 'root'@'localhost'"
    }
  ],
  "isError": true
}
```

## Troubleshooting

### "Error: Access denied for user"
- Verify DB_USER and DB_PASSWORD are correct
- Ensure the MySQL server is running
- Check user privileges for the target database

### "Error: Unknown database"
- Verify DB_NAME matches an existing database
- Use `get_schema()` to list available databases

### "Transaction already in progress"
- A transaction is already active. Call `commit_transaction()` or `rollback_transaction()` first

### Module not found errors
- Ensure dependencies are installed: `npm install`
- Verify the MCP is being run with tsx or node from the correct directory

## Performance Tips

1. **Use parameterized queries** for better performance and security
2. **Batch operations** when possible to reduce round trips
3. **Use appropriate indexes** on your database tables
4. **Limit result sets** with WHERE clauses and LIMIT to avoid large data transfers
5. **Monitor connection pool** usage in high-concurrency scenarios

## Limitations

- One transaction per MCP instance
- No support for stored procedures (can be added if needed)
- Result sets are converted to JSON for transport
- Maximum message size depends on Claude API limits
