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
  database: process.env.DB_NAME || "test_db",
};

let pool: mysql.Pool;

async function initializePool(): Promise<void> {
  pool = mysql.createPool(config);
}

const server = new Server({
  name: "risk-rules-db-mcp",
  version: "1.0.0",
}, {
  capabilities: {
    tools: {},
  },
});

// Tool: Get Risk Thresholds
const getRiskThresholdsTool: Tool = {
  name: "get_risk_thresholds",
  description: "Get risk assessment threshold configurations",
  inputSchema: {
    type: "object",
    properties: {},
    required: [],
  },
};

// Tool: Get Historical Risk Patterns
const getHistoricalRiskPatternsTool: Tool = {
  name: "get_historical_risk_patterns",
  description: "Get historical risk data and patterns from past assessments",
  inputSchema: {
    type: "object",
    properties: {
      status: {
        type: "string",
        description: "Filter by status (approved/rejected/pending)",
      },
      employment_type: { type: "string", description: "Filter by employment type" },
      risk_level: { type: "string", description: "Filter by risk level" },
      limit: { type: "number", description: "Number of records (default: 100)" },
      offset: { type: "number", description: "Pagination offset (default: 0)" },
    },
    required: [],
  },
};

// Tool: Get Anomaly Baselines
const getAnomalyBaselinesTool: Tool = {
  name: "get_anomaly_baselines",
  description: "Get statistical baselines for anomaly detection",
  inputSchema: {
    type: "object",
    properties: {},
    required: [],
  },
};

// Tool: Store Risk Assessment
const storeRiskAssessmentTool: Tool = {
  name: "store_risk_assessment",
  description: "Store financial risk assessment in database",
  inputSchema: {
    type: "object",
    properties: {
      application_id: { type: "string", description: "Application ID" },
      dti_ratio: { type: "number", description: "Debt-to-income ratio" },
      dti_risk_level: { type: "string", description: "DTI risk level" },
      credit_risk_level: { type: "string", description: "Credit risk level" },
      loan_amount_risk_level: { type: "string", description: "Loan amount risk level" },
      anomalies_detected: { type: "array", description: "Detected anomalies" },
      risk_score: { type: "number", description: "Risk score (0-100)" },
      overall_risk_level: { type: "string", description: "Overall risk level" },
      reasoning: { type: "string", description: "Risk assessment reasoning" },
    },
    required: [
      "application_id",
      "dti_ratio",
      "dti_risk_level",
      "credit_risk_level",
      "loan_amount_risk_level",
      "risk_score",
      "overall_risk_level",
      "reasoning",
    ],
  },
};

// Tool: Get Risk Assessment
const getRiskAssessmentTool: Tool = {
  name: "get_risk_assessment",
  description: "Retrieve stored risk assessment by application ID",
  inputSchema: {
    type: "object",
    properties: {
      application_id: { type: "string", description: "Application ID" },
    },
    required: ["application_id"],
  },
};

// Register tools
server.setRequestHandler(ListToolsRequestSchema, async () => ({
  tools: [
    getRiskThresholdsTool,
    getHistoricalRiskPatternsTool,
    getAnomalyBaselinesTool,
    storeRiskAssessmentTool,
    getRiskAssessmentTool,
  ],
}));

// Handle tool calls
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;

  try {
    if (name === "get_risk_thresholds") {
      return {
        content: [
          {
            type: "text" as const,
            text: JSON.stringify({
              dti_thresholds: {
                low_max: 36,
                medium_max: 50,
                high_max: 70,
              },
              credit_score_thresholds: {
                excellent: 750,
                good: 700,
                fair: 650,
                poor: 600,
              },
              loan_to_income_thresholds: {
                low: 3.0,
                medium: 5.0,
                high: 8.0,
              },
              age_thresholds: {
                young_min: 18,
                young_max: 25,
                prime_min: 25,
                prime_max: 60,
                senior_min: 60,
              },
              anomaly_thresholds: {
                income_very_low: 15000,
                income_very_high: 500000,
                loan_extremely_high_multiplier: 10,
                dti_critical: 70,
                credit_critical: 550,
              },
            }),
          },
        ],
      };
    }

    if (name === "get_historical_risk_patterns") {
      const { status, employment_type, risk_level, limit = 100, offset = 0 } = args as any;

      const connection = await pool.getConnection();

      let query = "SELECT * FROM risk_assessments WHERE 1=1";
      const params: any[] = [];

      if (status) {
        query += " AND (SELECT loan_applications.status FROM loan_applications WHERE loan_applications.application_id = risk_assessments.application_id) = ?";
        params.push(status);
      }
      if (risk_level) {
        query += " AND overall_risk_level = ?";
        params.push(risk_level);
      }

      query += " ORDER BY assessment_timestamp DESC LIMIT ? OFFSET ?";
      params.push(limit, offset);

      const [rows] = await connection.execute(query, params);
      connection.release();

      // Calculate statistics
      const patterns: any = {
        records: rows || [],
        statistics: {
          total_analyzed: Array.isArray(rows) ? rows.length : 0,
          avg_risk_score: 0,
          avg_dti_ratio: 0,
          risk_distribution: {
            low: 0,
            medium: 0,
            high: 0,
            very_high: 0,
          },
        },
      };

      if (Array.isArray(rows) && rows.length > 0) {
        const rowsArray = rows as any[];
        patterns.statistics.avg_risk_score =
          rowsArray.reduce((sum: number, r: any) => sum + (r.risk_score || 0), 0) / rowsArray.length;
        patterns.statistics.avg_dti_ratio =
          rowsArray.reduce((sum: number, r: any) => sum + (r.dti_ratio || 0), 0) / rowsArray.length;

        rowsArray.forEach((r: any) => {
          if (r.overall_risk_level in patterns.statistics.risk_distribution) {
            patterns.statistics.risk_distribution[r.overall_risk_level as string]++;
          }
        });
      }

      return {
        content: [
          {
            type: "text" as const,
            text: JSON.stringify(patterns),
          },
        ],
      };
    }

    if (name === "get_anomaly_baselines") {
      return {
        content: [
          {
            type: "text" as const,
            text: JSON.stringify({
              age_distribution: {
                mean: 40,
                median: 38,
                std_dev: 12,
                min: 18,
                max: 75,
              },
              income_distribution: {
                mean: 72000,
                median: 65000,
                std_dev: 35000,
                min: 20000,
                max: 500000,
              },
              credit_score_distribution: {
                mean: 710,
                median: 720,
                std_dev: 60,
                min: 300,
                max: 850,
              },
              dti_distribution: {
                mean: 38,
                median: 35,
                std_dev: 15,
                min: 5,
                max: 90,
              },
              loan_to_income_distribution: {
                mean: 4.2,
                median: 3.8,
                std_dev: 2.1,
                min: 0.5,
                max: 15,
              },
            }),
          },
        ],
      };
    }

    if (name === "store_risk_assessment") {
      const {
        application_id,
        dti_ratio,
        dti_risk_level,
        credit_risk_level,
        loan_amount_risk_level,
        anomalies_detected,
        risk_score,
        overall_risk_level,
        reasoning,
      } = args as any;

      const connection = await pool.getConnection();

      await connection.execute(
        `INSERT INTO risk_assessments (
          application_id, dti_ratio, dti_risk_level, credit_risk_level,
          loan_amount_risk_level, anomalies_detected, risk_score,
          overall_risk_level, reasoning, assessment_timestamp
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, NOW())
        ON DUPLICATE KEY UPDATE
          dti_ratio = VALUES(dti_ratio),
          dti_risk_level = VALUES(dti_risk_level),
          credit_risk_level = VALUES(credit_risk_level),
          loan_amount_risk_level = VALUES(loan_amount_risk_level),
          anomalies_detected = VALUES(anomalies_detected),
          risk_score = VALUES(risk_score),
          overall_risk_level = VALUES(overall_risk_level),
          reasoning = VALUES(reasoning),
          updated_timestamp = NOW()`,
        [
          application_id,
          dti_ratio,
          dti_risk_level,
          credit_risk_level,
          loan_amount_risk_level,
          JSON.stringify(anomalies_detected),
          risk_score,
          overall_risk_level,
          reasoning,
        ]
      );

      connection.release();

      return {
        content: [
          {
            type: "text" as const,
            text: JSON.stringify({
              success: true,
              message: "Risk assessment stored successfully",
              application_id: application_id,
            }),
          },
        ],
      };
    }

    if (name === "get_risk_assessment") {
      const { application_id } = args as any;

      const connection = await pool.getConnection();

      const [rows] = await connection.execute(
        "SELECT * FROM risk_assessments WHERE application_id = ? LIMIT 1",
        [application_id]
      );

      connection.release();

      if (!Array.isArray(rows) || rows.length === 0) {
        return {
          content: [
            {
              type: "text" as const,
              text: JSON.stringify({
                success: false,
                error: "Risk assessment not found",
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
    console.error("Risk Rules DB MCP initialized and ready");

    const transport = new StdioServerTransport();
    await server.connect(transport);
    console.error("Risk Rules DB MCP server connected");
  } catch (error) {
    console.error("Failed to start Risk Rules DB MCP:", error);
    process.exit(1);
  }
}

main();
