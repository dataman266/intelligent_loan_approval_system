import {
  Server,
} from "@modelcontextprotocol/sdk/server/index.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import * as mysql from "mysql2/promise";
import { Tool } from "@modelcontextprotocol/sdk/types.js";
import { ListToolsRequestSchema, CallToolRequestSchema } from "@modelcontextprotocol/sdk/types.js";

interface MySQLConfig {
  host: string;
  port: number;
  user: string;
  password: string;
  database: string;
}

const config: MySQLConfig = {
  host: process.env.DB_HOST || "localhost",
  port: parseInt(process.env.DB_PORT || "3306"),
  user: process.env.DB_USER || "root",
  password: process.env.DB_PASSWORD || "",
  database: process.env.DB_NAME || "test",
};

let pool: mysql.Pool;

async function initializePool(): Promise<void> {
  pool = mysql.createPool(config);
}

const server = new Server({
  name: "mysql-mcp",
  version: "1.0.0",
}, {
  capabilities: {
    tools: {},
  },
});

// Tool: Execute SQL Query
const executeSqlTool: Tool = {
  name: "execute_sql",
  description: "Execute a SQL query against the MySQL database",
  inputSchema: {
    type: "object",
    properties: {
      query: {
        type: "string",
        description: "The SQL query to execute",
      },
      params: {
        type: "array",
        description: "Optional parameterized query values",
        items: { type: ["string", "number", "boolean", "null"] },
      },
    },
    required: ["query"],
  },
};

// Tool: Get Schema
const getSchemaTool: Tool = {
  name: "get_schema",
  description: "Get database schema information (databases, tables, columns)",
  inputSchema: {
    type: "object",
    properties: {
      database: {
        type: "string",
        description: "Database name (optional, uses default if not provided)",
      },
      table: {
        type: "string",
        description: "Table name (optional, returns all tables if not provided)",
      },
    },
    required: [],
  },
};

// Tool: Begin Transaction
const beginTransactionTool: Tool = {
  name: "begin_transaction",
  description: "Begin a new database transaction",
  inputSchema: {
    type: "object",
    properties: {},
    required: [],
  },
};

// Tool: Commit Transaction
const commitTransactionTool: Tool = {
  name: "commit_transaction",
  description: "Commit the current transaction",
  inputSchema: {
    type: "object",
    properties: {},
    required: [],
  },
};

// Tool: Rollback Transaction
const rollbackTransactionTool: Tool = {
  name: "rollback_transaction",
  description: "Rollback the current transaction",
  inputSchema: {
    type: "object",
    properties: {},
    required: [],
  },
};

let currentConnection: mysql.Connection | null = null;

// Register tools
server.setRequestHandler(ListToolsRequestSchema, async () => ({
  tools: [
    executeSqlTool,
    getSchemaTool,
    beginTransactionTool,
    commitTransactionTool,
    rollbackTransactionTool,
  ],
}));

// Handle tool calls
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;

  try {
    if (name === "execute_sql") {
      const { query, params } = args as {
        query: string;
        params?: (string | number | boolean | null)[];
      };

      const connection = currentConnection || (await pool.getConnection());
      const [rows] = await connection.execute(query, params || []);

      if (!currentConnection) {
        await (connection as any).release?.();
      }

      return {
        content: [
          {
            type: "text" as const,
            text: JSON.stringify(rows, null, 2),
          },
        ],
      };
    }

    if (name === "get_schema") {
      const { database, table } = args as {
        database?: string;
        table?: string;
      };
      const connection = await pool.getConnection();

      let result = {};

      if (!database && !table) {
        const [databases] = await connection.query(
          "SELECT SCHEMA_NAME FROM INFORMATION_SCHEMA.SCHEMATA"
        );
        result = databases;
      } else if (database && !table) {
        const [tables] = await connection.query(
          "SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_SCHEMA = ?",
          [database]
        );
        result = tables;
      } else if (database && table) {
        const [columns] = await connection.query(
          "SELECT COLUMN_NAME, COLUMN_TYPE, IS_NULLABLE, COLUMN_KEY, COLUMN_DEFAULT FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA = ? AND TABLE_NAME = ?",
          [database, table]
        );
        result = columns;
      }

      await connection.end();

      return {
        content: [
          {
            type: "text" as const,
            text: JSON.stringify(result, null, 2),
          },
        ],
      };
    }

    if (name === "begin_transaction") {
      if (currentConnection) {
        throw new Error("Transaction already in progress");
      }

      currentConnection = await pool.getConnection();
      await currentConnection.beginTransaction();

      return {
        content: [
          {
            type: "text" as const,
            text: "Transaction started",
          },
        ],
      };
    }

    if (name === "commit_transaction") {
      if (!currentConnection) {
        throw new Error("No transaction in progress");
      }

      await currentConnection.commit();
      await (currentConnection as any).release?.();
      currentConnection = null;

      return {
        content: [
          {
            type: "text" as const,
            text: "Transaction committed",
          },
        ],
      };
    }

    if (name === "rollback_transaction") {
      if (!currentConnection) {
        throw new Error("No transaction in progress");
      }

      await currentConnection.rollback();
      await (currentConnection as any).release?.();
      currentConnection = null;

      return {
        content: [
          {
            type: "text" as const,
            text: "Transaction rolled back",
          },
        ],
      };
    }

    throw new Error(`Unknown tool: ${name}`);
  } catch (error) {
    const errorMessage =
      error instanceof Error ? error.message : String(error);
    return {
      content: [
        {
          type: "text" as const,
          text: `Error: ${errorMessage}`,
        },
      ],
      isError: true,
    };
  }
});

async function main() {
  try {
    await initializePool();
    console.error("MySQL MCP initialized and ready");

    const transport = new StdioServerTransport();
    await server.connect(transport);
    console.error("MySQL MCP server connected");
  } catch (error) {
    console.error("Failed to start MySQL MCP:", error);
    process.exit(1);
  }
}

main();
