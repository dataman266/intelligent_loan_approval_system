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

interface LoanApplication {
  id?: number;
  application_id: string;
  application_number: string;
  applicant_id: string;
  age: number;
  income: number;
  employment_type: string;
  credit_score: number;
  loan_amount: number;
  tenure_months: number;
  existing_liabilities: number;
  location: string;
  status: string;
  approval_probability?: number;
  approval_reason?: string;
  application_timestamp: string;
}

const config: MySQLConfig = {
  host: process.env.DB_HOST || "localhost",
  port: parseInt(process.env.DB_PORT || "3306"),
  user: process.env.DB_USER || "root",
  password: process.env.DB_PASSWORD || "",
  database: process.env.DB_NAME || "test_db",
};

let pool: mysql.Pool;

async function initializePool(): Promise<void> {
  pool = mysql.createPool(config);
}

const server = new Server({
  name: "applicant-db-mcp",
  version: "1.0.0",
}, {
  capabilities: {
    tools: {},
  },
});

// Tool: Create Application
const createApplicationTool: Tool = {
  name: "create_application",
  description: "Create a new loan application in the database",
  inputSchema: {
    type: "object",
    properties: {
      applicant_id: { type: "string", description: "Unique applicant identifier" },
      age: { type: "number", description: "Applicant age" },
      income: { type: "number", description: "Annual income" },
      employment_type: { type: "string", description: "Type of employment" },
      credit_score: { type: "number", description: "Credit score (300-850)" },
      loan_amount: { type: "number", description: "Requested loan amount" },
      tenure_months: { type: "number", description: "Loan tenure in months" },
      existing_liabilities: { type: "number", description: "Existing liabilities" },
      location: { type: "string", description: "Location (city/state)" },
      status: {
        type: "string",
        description: "Application status (pending/approved/rejected)",
        default: "pending",
      },
      approval_probability: {
        type: "number",
        description: "Approval probability (0-1)",
      },
      approval_reason: { type: "string", description: "Reason for decision" },
    },
    required: [
      "applicant_id",
      "age",
      "income",
      "employment_type",
      "credit_score",
      "loan_amount",
      "tenure_months",
      "existing_liabilities",
      "location",
    ],
  },
};

// Tool: Get Application
const getApplicationTool: Tool = {
  name: "get_application",
  description: "Retrieve a specific loan application by ID",
  inputSchema: {
    type: "object",
    properties: {
      application_id: { type: "string", description: "Application ID" },
      applicant_id: { type: "string", description: "Applicant ID" },
    },
    required: [],
  },
};

// Tool: List Applications
const listApplicationsTool: Tool = {
  name: "list_applications",
  description: "List loan applications with optional filters",
  inputSchema: {
    type: "object",
    properties: {
      status: {
        type: "string",
        description: "Filter by status (pending/approved/rejected)",
      },
      employment_type: { type: "string", description: "Filter by employment type" },
      location: { type: "string", description: "Filter by location" },
      credit_score_min: { type: "number", description: "Minimum credit score" },
      credit_score_max: { type: "number", description: "Maximum credit score" },
      limit: { type: "number", description: "Number of records to return (default: 50)" },
      offset: { type: "number", description: "Offset for pagination (default: 0)" },
    },
    required: [],
  },
};

// Tool: Update Application
const updateApplicationTool: Tool = {
  name: "update_application",
  description: "Update loan application status or decision",
  inputSchema: {
    type: "object",
    properties: {
      application_id: { type: "string", description: "Application ID to update" },
      status: { type: "string", description: "New status (pending/approved/rejected)" },
      approval_probability: { type: "number", description: "Approval probability" },
      approval_reason: { type: "string", description: "Reason for decision" },
    },
    required: ["application_id"],
  },
};

// Tool: Delete Application
const deleteApplicationTool: Tool = {
  name: "delete_application",
  description: "Soft delete a loan application (mark as deleted)",
  inputSchema: {
    type: "object",
    properties: {
      application_id: { type: "string", description: "Application ID to delete" },
    },
    required: ["application_id"],
  },
};

// Register tools
server.setRequestHandler(ListToolsRequestSchema, async () => ({
  tools: [
    createApplicationTool,
    getApplicationTool,
    listApplicationsTool,
    updateApplicationTool,
    deleteApplicationTool,
  ],
}));

// Handle tool calls
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;

  try {
    if (name === "create_application") {
      const data = args as any;
      const connection = await pool.getConnection();

      // Check if applicant already has an active application
      const [existing] = await connection.execute(
        "SELECT id FROM loan_applications WHERE applicant_id = ? AND is_deleted = FALSE",
        [data.applicant_id]
      );

      if (Array.isArray(existing) && existing.length > 0) {
        connection.release();
        return {
          content: [
            {
              type: "text" as const,
              text: JSON.stringify({
                success: false,
                error: "Applicant already has an active application",
                applicant_id: data.applicant_id,
              }),
            },
          ],
          isError: true,
        };
      }

      // Generate application number
      const timestamp = new Date().toISOString().replace(/[^0-9]/g, "").slice(0, 14);
      const application_number = `APP-${timestamp}`;

      // Insert new application
      const [result] = await connection.execute(
        `INSERT INTO loan_applications (
          application_id, application_number, applicant_id, age, income,
          employment_type, credit_score, loan_amount, tenure_months,
          existing_liabilities, location, status, approval_probability,
          approval_reason, application_timestamp, is_deleted
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, FALSE)`,
        [
          data.applicant_id,
          application_number,
          data.applicant_id,
          data.age,
          data.income,
          data.employment_type,
          data.credit_score,
          data.loan_amount,
          data.tenure_months,
          data.existing_liabilities,
          data.location,
          data.status || "pending",
          data.approval_probability || null,
          data.approval_reason || null,
          new Date().toISOString(),
        ]
      );

      connection.release();

      return {
        content: [
          {
            type: "text" as const,
            text: JSON.stringify({
              success: true,
              application_id: data.applicant_id,
              application_number: application_number,
              message: "Application created successfully",
              timestamp: new Date().toISOString(),
            }),
          },
        ],
      };
    }

    if (name === "get_application") {
      const { application_id, applicant_id } = args as any;

      if (!application_id && !applicant_id) {
        return {
          content: [
            {
              type: "text" as const,
              text: JSON.stringify({
                success: false,
                error: "Either application_id or applicant_id must be provided",
              }),
            },
          ],
          isError: true,
        };
      }

      const connection = await pool.getConnection();
      let query = "SELECT * FROM loan_applications WHERE is_deleted = FALSE AND (";
      const params: any[] = [];

      if (application_id) {
        query += "application_id = ?";
        params.push(application_id);
      }
      if (applicant_id) {
        if (application_id) query += " OR ";
        query += "applicant_id = ?";
        params.push(applicant_id);
      }
      query += ") LIMIT 1";

      const [rows] = await connection.execute(query, params);
      connection.release();

      if (Array.isArray(rows) && rows.length === 0) {
        return {
          content: [
            {
              type: "text" as const,
              text: JSON.stringify({
                success: false,
                error: "Application not found",
              }),
            },
          ],
          isError: true,
        };
      }

      return {
        content: [
          {
            type: "text" as const,
            text: JSON.stringify({
              success: true,
              data: Array.isArray(rows) ? rows[0] : rows,
            }),
          },
        ],
      };
    }

    if (name === "list_applications") {
      const {
        status,
        employment_type,
        location,
        credit_score_min,
        credit_score_max,
        limit = 50,
        offset = 0,
      } = args as any;

      let query = "SELECT * FROM loan_applications WHERE is_deleted = FALSE";
      const params: any[] = [];

      if (status) {
        query += " AND status = ?";
        params.push(status);
      }
      if (employment_type) {
        query += " AND employment_type = ?";
        params.push(employment_type);
      }
      if (location) {
        query += " AND location = ?";
        params.push(location);
      }
      if (credit_score_min !== undefined) {
        query += " AND credit_score >= ?";
        params.push(credit_score_min);
      }
      if (credit_score_max !== undefined) {
        query += " AND credit_score <= ?";
        params.push(credit_score_max);
      }

      // Get total count
      const countQuery = query.replace(/SELECT \*/, "SELECT COUNT(*) as total");
      const connection = await pool.getConnection();
      const [countResult] = await connection.execute(countQuery, params);
      const total_count = Array.isArray(countResult) && countResult[0]
        ? (countResult[0] as any).total
        : 0;

      // Get paginated results
      query += " ORDER BY application_timestamp DESC LIMIT ? OFFSET ?";
      params.push(limit, offset);

      const [rows] = await connection.execute(query, params);
      connection.release();

      return {
        content: [
          {
            type: "text" as const,
            text: JSON.stringify({
              success: true,
              data: rows || [],
              total_count: total_count,
              returned_count: Array.isArray(rows) ? rows.length : 0,
              limit: limit,
              offset: offset,
            }),
          },
        ],
      };
    }

    if (name === "update_application") {
      const { application_id, status, approval_probability, approval_reason } = args as any;

      const connection = await pool.getConnection();

      // Check if application exists
      const [existing] = await connection.execute(
        "SELECT id FROM loan_applications WHERE application_id = ? AND is_deleted = FALSE",
        [application_id]
      );

      if (!Array.isArray(existing) || existing.length === 0) {
        connection.release();
        return {
          content: [
            {
              type: "text" as const,
              text: JSON.stringify({
                success: false,
                error: "Application not found",
              }),
            },
          ],
          isError: true,
        };
      }

      // Build update query
      let updateQuery = "UPDATE loan_applications SET updated_timestamp = NOW()";
      const params: any[] = [];

      if (status) {
        updateQuery += ", status = ?";
        params.push(status);
      }
      if (approval_probability !== undefined) {
        updateQuery += ", approval_probability = ?";
        params.push(approval_probability);
      }
      if (approval_reason) {
        updateQuery += ", approval_reason = ?";
        params.push(approval_reason);
      }

      updateQuery += " WHERE application_id = ?";
      params.push(application_id);

      await connection.execute(updateQuery, params);

      // Get updated record
      const [updated] = await connection.execute(
        "SELECT * FROM loan_applications WHERE application_id = ?",
        [application_id]
      );

      connection.release();

      return {
        content: [
          {
            type: "text" as const,
            text: JSON.stringify({
              success: true,
              message: "Application updated successfully",
              data: Array.isArray(updated) ? updated[0] : updated,
            }),
          },
        ],
      };
    }

    if (name === "delete_application") {
      const { application_id } = args as any;

      const connection = await pool.getConnection();

      // Check if application exists
      const [existing] = await connection.execute(
        "SELECT id FROM loan_applications WHERE application_id = ? AND is_deleted = FALSE",
        [application_id]
      );

      if (!Array.isArray(existing) || existing.length === 0) {
        connection.release();
        return {
          content: [
            {
              type: "text" as const,
              text: JSON.stringify({
                success: false,
                error: "Application not found or already deleted",
              }),
            },
          ],
          isError: true,
        };
      }

      // Soft delete
      await connection.execute(
        "UPDATE loan_applications SET is_deleted = TRUE, updated_timestamp = NOW() WHERE application_id = ?",
        [application_id]
      );

      connection.release();

      return {
        content: [
          {
            type: "text" as const,
            text: JSON.stringify({
              success: true,
              message: "Application deleted successfully",
              application_id: application_id,
            }),
          },
        ],
      };
    }

    return {
      content: [
        {
          type: "text" as const,
          text: JSON.stringify({
            success: false,
            error: `Unknown tool: ${name}`,
          }),
        },
      ],
      isError: true,
    };
  } catch (error) {
    const errorMessage = error instanceof Error ? error.message : String(error);
    return {
      content: [
        {
          type: "text" as const,
          text: JSON.stringify({
            success: false,
            error: errorMessage,
          }),
        },
      ],
      isError: true,
    };
  }
});

async function main() {
  try {
    await initializePool();
    console.error("Applicant DB MCP initialized and ready");

    const transport = new StdioServerTransport();
    await server.connect(transport);
    console.error("Applicant DB MCP server connected");
  } catch (error) {
    console.error("Failed to start Applicant DB MCP:", error);
    process.exit(1);
  }
}

main();
