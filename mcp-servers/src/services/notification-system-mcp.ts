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

// Database configuration
const dbConfig: MySQLConfig = {
  host: process.env.DB_HOST || "localhost",
  port: parseInt(process.env.DB_PORT || "3306"),
  user: process.env.DB_USER || "root",
  password: process.env.DB_PASSWORD || "Tek@12345",
  database: process.env.DB_NAME || "test_db"
};

let pool: mysql.Pool | null = null;

const server = new Server({
  name: "notification-system-mcp",
  version: "1.0.0",
}, {
  capabilities: {
    tools: {},
  },
});

// Initialize database pool
async function initializeDatabase() {
  if (pool) return pool;

  try {
    pool = mysql.createPool({
      host: dbConfig.host,
      port: dbConfig.port,
      user: dbConfig.user,
      password: dbConfig.password,
      database: dbConfig.database,
      waitForConnections: true,
      connectionLimit: 10,
      queueLimit: 0
    });

    console.error("NotificationSystem MCP initialized and ready");
    return pool;
  } catch (error) {
    console.error("Failed to initialize database pool:", error);
    throw error;
  }
}

// Tool definitions
const createNotificationTool: Tool = {
  name: "create_notification",
  description: "Create a new notification for a compliance case",
  inputSchema: {
    type: "object",
    properties: {
      case_id: {
        type: "string",
        description: "Case ID for the notification"
      },
      action_type: {
        type: "string",
        description: "Type of action"
      },
      summary: {
        type: "string",
        description: "Notification summary/message"
      },
      timestamp: {
        type: "string",
        description: "ISO timestamp (optional)"
      }
    },
    required: ["case_id", "action_type", "summary"]
  }
};

const getNotificationsTool: Tool = {
  name: "get_notifications",
  description: "Get notifications for a specific case",
  inputSchema: {
    type: "object",
    properties: {
      case_id: {
        type: "string",
        description: "Case ID to retrieve notifications for"
      },
      limit: {
        type: "number",
        description: "Maximum number of notifications (default 50)"
      },
      offset: {
        type: "number",
        description: "Pagination offset (default 0)"
      }
    },
    required: ["case_id"]
  }
};

const updateNotificationStatusTool: Tool = {
  name: "update_notification_status",
  description: "Update notification status (read, archived, etc)",
  inputSchema: {
    type: "object",
    properties: {
      notification_id: {
        type: "string",
        description: "Notification ID to update"
      },
      status: {
        type: "string",
        description: "New status (sent, read, archived)"
      }
    },
    required: ["notification_id", "status"]
  }
};

const executeComplianceActionTool: Tool = {
  name: "execute_compliance_action",
  description: "Execute a compliance action on a case",
  inputSchema: {
    type: "object",
    properties: {
      case_id: {
        type: "string",
        description: "Case ID"
      },
      action_type: {
        type: "string",
        description: "Type of action to execute"
      },
      parameters: {
        type: "object",
        description: "Action parameters"
      },
      executed_by: {
        type: "string",
        description: "User executing the action"
      }
    },
    required: ["case_id", "action_type"]
  }
};

const getCaseStatusTool: Tool = {
  name: "get_case_status",
  description: "Get current status of a compliance case",
  inputSchema: {
    type: "object",
    properties: {
      case_id: {
        type: "string",
        description: "Case ID to get status for"
      }
    },
    required: ["case_id"]
  }
};

const getComplianceActionsTool: Tool = {
  name: "get_compliance_actions",
  description: "Get list of available compliance actions",
  inputSchema: {
    type: "object",
    properties: {},
    required: []
  }
};

// Tool implementation handlers
async function handleCreateNotification(params: any): Promise<string> {
  const connPool = pool || await initializeDatabase();
  const conn = await connPool.getConnection();

  try {
    const notification_id = `NOTIF-${Date.now()}-${Math.random().toString(36).substring(7).toUpperCase()}`;
    const timestamp = params.timestamp || new Date().toISOString();

    const query = `
      INSERT INTO notifications
      (notification_id, case_id, action_type, summary, status, notification_timestamp)
      VALUES (?, ?, ?, ?, 'sent', ?)
    `;

    await conn.execute(query, [
      notification_id,
      params.case_id,
      params.action_type,
      params.summary,
      timestamp
    ]);

    return JSON.stringify({
      success: true,
      message: "Notification created successfully",
      notification_id: notification_id,
      case_id: params.case_id,
      timestamp: timestamp,
      summary: params.summary
    });
  } finally {
    (conn as any).release?.();
  }
}

async function handleGetNotifications(params: any): Promise<string> {
  const connPool = pool || await initializeDatabase();
  const conn = await connPool.getConnection();

  try {
    const limit = params.limit || 50;
    const offset = params.offset || 0;

    const query = `
      SELECT notification_id, case_id, action_type, summary, status,
             notification_timestamp, created_at
      FROM notifications
      WHERE case_id = ?
      ORDER BY notification_timestamp DESC
      LIMIT ? OFFSET ?
    `;

    const [rows] = await conn.execute(query, [params.case_id, limit, offset]);
    const notifications = rows as any[];

    return JSON.stringify({
      success: true,
      case_id: params.case_id,
      count: notifications.length,
      notifications: notifications.map((n) => ({
        notification_id: n.notification_id,
        case_id: n.case_id,
        action_type: n.action_type,
        summary: n.summary,
        status: n.status,
        timestamp: n.notification_timestamp,
        created_at: n.created_at
      }))
    });
  } finally {
    (conn as any).release?.();
  }
}

async function handleUpdateNotificationStatus(params: any): Promise<string> {
  const connPool = pool || await initializeDatabase();
  const conn = await connPool.getConnection();

  try {
    const query = `
      UPDATE notifications
      SET status = ?
      WHERE notification_id = ?
    `;

    await conn.execute(query, [params.status, params.notification_id]);

    return JSON.stringify({
      success: true,
      message: `Notification status updated to ${params.status}`,
      notification_id: params.notification_id
    });
  } finally {
    (conn as any).release?.();
  }
}

async function handleExecuteComplianceAction(params: any): Promise<string> {
  const connPool = pool || await initializeDatabase();
  const conn = await connPool.getConnection();

  try {
    const action_id = `ACT-${Date.now()}-${Math.random().toString(36).substring(7).toUpperCase()}`;

    const query = `
      INSERT INTO compliance_actions
      (case_id, action_type, status, executed_by, parameters)
      VALUES (?, ?, 'completed', ?, ?)
    `;

    await conn.execute(query, [
      params.case_id,
      params.action_type,
      params.executed_by || "system",
      JSON.stringify(params.parameters || {})
    ]);

    return JSON.stringify({
      success: true,
      message: "Action executed successfully",
      case_id: params.case_id,
      action_type: params.action_type,
      action_id: action_id,
      timestamp: new Date().toISOString()
    });
  } finally {
    (conn as any).release?.();
  }
}

async function handleGetCaseStatus(case_id: string): Promise<string> {
  const connPool = pool || await initializeDatabase();
  const conn = await connPool.getConnection();

  try {
    const [caseRows] = await conn.execute(
      "SELECT * FROM compliance_cases WHERE case_id = ?",
      [case_id]
    );

    if ((caseRows as any[]).length === 0) {
      return JSON.stringify({
        success: false,
        message: "Case not found",
        case_id
      });
    }

    const caseData = (caseRows as any[])[0];

    const [actionRows] = await conn.execute(
      "SELECT * FROM compliance_actions WHERE case_id = ? ORDER BY created_at DESC",
      [case_id]
    );

    const actions = actionRows as any[];

    const [notifRows] = await conn.execute(
      "SELECT * FROM notifications WHERE case_id = ? ORDER BY notification_timestamp DESC",
      [case_id]
    );

    const notifications = notifRows as any[];

    return JSON.stringify({
      success: true,
      case: {
        case_id: caseData.case_id,
        status: caseData.status,
        action_type: caseData.action_type,
        created_at: caseData.created_at,
        updated_timestamp: caseData.updated_timestamp
      },
      actions: actions.length,
      notifications: notifications.length,
      latest_notification: notifications.length > 0 ? {
        notification_id: notifications[0].notification_id,
        action_type: notifications[0].action_type,
        summary: notifications[0].summary,
        timestamp: notifications[0].notification_timestamp
      } : null
    });
  } finally {
    (conn as any).release?.();
  }
}

function handleGetComplianceActions(): string {
  const actions = {
    available_actions: [
      {
        id: "approve_disburse",
        name: "Approve & Disburse",
        description: "Approve loan and disburse funds",
        category: "approval",
        requires_verification: ["fraud_check", "employment_verification"],
        notification_template: "Loan approved - funds will be disbursed within 24 hours"
      },
      {
        id: "reject_application",
        name: "Reject Application",
        description: "Reject the loan application",
        category: "rejection",
        requires_verification: ["regulatory_check"],
        notification_template: "Application rejected - reason provided separately"
      },
      {
        id: "request_review",
        name: "Request Manual Review",
        description: "Route to underwriting team for manual review",
        category: "review",
        requires_verification: ["underwriter_assignment"],
        notification_template: "Application under review by underwriting team"
      }
    ],
    action_categories: {
      approval: "Application approval actions",
      rejection: "Application rejection actions",
      review: "Manual review actions"
    }
  };

  return JSON.stringify(actions);
}

// Register tools
server.setRequestHandler(ListToolsRequestSchema, async () => ({
  tools: [
    createNotificationTool,
    getNotificationsTool,
    updateNotificationStatusTool,
    executeComplianceActionTool,
    getCaseStatusTool,
    getComplianceActionsTool
  ],
}));

// Handle tool calls
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;

  try {
    let result: string;

    if (name === "create_notification") {
      result = await handleCreateNotification(args as any);
    } else if (name === "get_notifications") {
      result = await handleGetNotifications(args as any);
    } else if (name === "update_notification_status") {
      result = await handleUpdateNotificationStatus(args as any);
    } else if (name === "execute_compliance_action") {
      result = await handleExecuteComplianceAction(args as any);
    } else if (name === "get_case_status") {
      result = await handleGetCaseStatus((args as any).case_id);
    } else if (name === "get_compliance_actions") {
      result = handleGetComplianceActions();
    } else {
      return {
        content: [
          {
            type: "text" as const,
            text: JSON.stringify({ success: false, error: `Unknown tool: ${name}` }),
          },
        ],
        isError: true,
      };
    }

    return {
      content: [
        {
          type: "text" as const,
          text: result,
        },
      ],
    };
  } catch (error) {
    const errorMessage = error instanceof Error ? error.message : String(error);
    return {
      content: [
        {
          type: "text" as const,
          text: JSON.stringify({ success: false, error: errorMessage }),
        },
      ],
      isError: true,
    };
  }
});

async function main() {
  try {
    await initializeDatabase();
    console.error("Notification System MCP initialized and ready");

    const transport = new StdioServerTransport();
    await server.connect(transport);
    console.error("Notification System MCP server connected");
  } catch (error) {
    console.error("Failed to start Notification System MCP:", error);
    process.exit(1);
  }
}

main();
