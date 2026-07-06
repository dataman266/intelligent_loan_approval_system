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
  name: "decision-synthesis-mcp",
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

    console.error("Decision Synthesis MCP initialized and ready");
    return pool;
  } catch (error) {
    console.error("Failed to initialize database pool:", error);
    throw error;
  }
}

// Tool definitions
const getDecisionThresholdsTool: Tool = {
  name: "get_decision_thresholds",
  description: "Get all decision threshold configurations and scoring weights",
  inputSchema: {
    type: "object",
    properties: {},
    required: []
  }
};

const getLoanPoliciesTool: Tool = {
  name: "get_loan_policies",
  description: "Get applicable loan policies and decision criteria",
  inputSchema: {
    type: "object",
    properties: {},
    required: []
  }
};

const getHistoricalDecisionsTool: Tool = {
  name: "get_historical_decisions",
  description: "Query historical decision data with filters",
  inputSchema: {
    type: "object",
    properties: {
      classification: {
        type: "string",
        description: "Filter by Approve/Reject/Review"
      },
      date_from: {
        type: "string",
        description: "Start date for filtering"
      },
      date_to: {
        type: "string",
        description: "End date for filtering"
      },
      min_confidence: {
        type: "number",
        description: "Minimum confidence level (0-100)"
      },
      max_confidence: {
        type: "number",
        description: "Maximum confidence level (0-100)"
      },
      limit: {
        type: "number",
        description: "Number of records to return (1-1000)"
      },
      offset: {
        type: "number",
        description: "Pagination offset"
      }
    },
    required: []
  }
};

const storeLoanDecisionTool: Tool = {
  name: "store_loan_decision",
  description: "Store a loan decision in the database with audit trail",
  inputSchema: {
    type: "object",
    properties: {
      application_id: {
        type: "string",
        description: "Unique application identifier"
      },
      classification: {
        type: "string",
        description: "Approve/Reject/Review"
      },
      risk_score: {
        type: "number",
        description: "Risk score (0-100)"
      },
      confidence_level: {
        type: "number",
        description: "Confidence level (0-100)"
      },
      key_factors: {
        type: "string",
        description: "JSON string of key decision factors"
      },
      explanation: {
        type: "string",
        description: "Natural language explanation"
      },
      decision_rationale: {
        type: "string",
        description: "JSON string of decision rationale"
      },
      approval_score: {
        type: "number",
        description: "Approval score (0-1)"
      }
    },
    required: [
      "application_id",
      "classification",
      "risk_score",
      "confidence_level",
      "key_factors",
      "explanation",
      "decision_rationale"
    ]
  }
};

const getLoanDecisionTool: Tool = {
  name: "get_loan_decision",
  description: "Retrieve a stored loan decision by application ID",
  inputSchema: {
    type: "object",
    properties: {
      application_id: {
        type: "string",
        description: "Application ID to retrieve"
      }
    },
    required: ["application_id"]
  }
};

const auditDecisionTool: Tool = {
  name: "audit_decision",
  description: "Get full audit trail for a loan decision",
  inputSchema: {
    type: "object",
    properties: {
      application_id: {
        type: "string",
        description: "Application ID to audit"
      }
    },
    required: ["application_id"]
  }
};

// Tool implementation handlers
function handleGetDecisionThresholds(): string {
  const thresholds = {
    approval_score: {
      approve_threshold: 0.40,
      reject_threshold: 0.65,
      review_range_min: 0.40,
      review_range_max: 0.65
    },
    confidence: {
      min_confidence_approve: 75,
      min_confidence_reject: 60,
      min_confidence_review: 50
    },
    dti_thresholds: {
      low_max: 0.36,
      medium_max: 0.50,
      high_max: 0.70
    },
    credit_score_thresholds: {
      excellent: 750,
      good: 700,
      fair: 650,
      poor: 600,
      very_poor: 0
    },
    loan_to_income_thresholds: {
      low_max: 3.0,
      medium_max: 5.0,
      high_max: 8.0
    },
    age_thresholds: {
      min_age: 18,
      optimal_min: 25,
      optimal_max: 55,
      max_age: 75
    },
    scoring_weights: {
      dti_risk_weight: 0.30,
      credit_risk_weight: 0.35,
      loan_risk_weight: 0.25,
      income_stability_weight: 0.10
    }
  };

  return JSON.stringify(thresholds, null, 2);
}

function handleGetLoanPolicies(): string {
  const policies = {
    effective_date: new Date().toISOString(),
    policies: [
      {
        policy_id: "POL-001",
        name: "Primary Approval Policy",
        description: "Main policy for loan approvals",
        conditions: {
          approval_score: "< 0.40",
          confidence_level: "> 75%",
          anomalies: "No critical anomalies"
        }
      },
      {
        policy_id: "POL-002",
        name: "Rejection Policy",
        description: "Policy for loan rejections",
        conditions: {
          approval_score: ">= 0.65",
          confidence_level: "> 60%",
          risk_level: "Very High"
        }
      },
      {
        policy_id: "POL-003",
        name: "Manual Review Policy",
        description: "Policy for cases requiring manual review",
        conditions: {
          approval_score: "0.40-0.65 OR",
          confidence_level: "< 60%",
          conflicting_signals: "Present"
        }
      }
    ],
    appeal_process: {
      allowed: true,
      max_appeals: 2,
      review_period_days: 30
    }
  };

  return JSON.stringify(policies, null, 2);
}

async function handleGetHistoricalDecisions(params: any): Promise<string> {
  const connPool = pool || await initializeDatabase();
  const conn = await connPool.getConnection();

  try {
    let query = "SELECT * FROM loan_decisions WHERE 1=1";
    const queryParams: any[] = [];

    if (params.classification) {
      query += " AND classification = ?";
      queryParams.push(params.classification);
    }

    if (params.date_from) {
      query += " AND decision_timestamp >= ?";
      queryParams.push(params.date_from);
    }

    if (params.date_to) {
      query += " AND decision_timestamp <= ?";
      queryParams.push(params.date_to);
    }

    if (params.min_confidence !== undefined) {
      query += " AND confidence_level >= ?";
      queryParams.push(params.min_confidence);
    }

    if (params.max_confidence !== undefined) {
      query += " AND confidence_level <= ?";
      queryParams.push(params.max_confidence);
    }

    query += " ORDER BY decision_timestamp DESC";

    const limit = params.limit || 100;
    const offset = params.offset || 0;

    query += " LIMIT ? OFFSET ?";
    queryParams.push(limit, offset);

    const [rows] = await conn.execute(query, queryParams);
    const records = rows as any[];

    const approve_count = records.filter((r) => r.classification === "Approve").length;
    const reject_count = records.filter((r) => r.classification === "Reject").length;
    const review_count = records.filter((r) => r.classification === "Review").length;

    const avg_confidence =
      records.length > 0
        ? (records.reduce((sum: number, r: any) => sum + r.confidence_level, 0) / records.length).toFixed(2)
        : 0;

    const avg_risk_score =
      records.length > 0
        ? (records.reduce((sum: number, r: any) => sum + r.risk_score, 0) / records.length).toFixed(2)
        : 0;

    const statistics = {
      total_analyzed: records.length,
      approval_rate: ((approve_count / records.length) * 100).toFixed(2) + "%",
      rejection_rate: ((reject_count / records.length) * 100).toFixed(2) + "%",
      review_rate: ((review_count / records.length) * 100).toFixed(2) + "%",
      avg_confidence: avg_confidence,
      avg_risk_score: avg_risk_score,
      distribution: {
        approved: approve_count,
        rejected: reject_count,
        review: review_count
      }
    };

    return JSON.stringify({ records, statistics }, null, 2);
  } finally {
    (conn as any).release?.();
  }
}

async function handleStoreLoanDecision(params: any): Promise<string> {
  const connPool = pool || await initializeDatabase();
  const conn = await connPool.getConnection();

  try {
    const query = `
      INSERT INTO loan_decisions
      (application_id, classification, risk_score, confidence_level,
       key_factors, explanation, decision_rationale, approval_score, decision_timestamp)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?, NOW())
      ON DUPLICATE KEY UPDATE
        classification = VALUES(classification),
        risk_score = VALUES(risk_score),
        confidence_level = VALUES(confidence_level),
        key_factors = VALUES(key_factors),
        explanation = VALUES(explanation),
        decision_rationale = VALUES(decision_rationale),
        approval_score = VALUES(approval_score),
        updated_timestamp = NOW()
    `;

    await conn.execute(query, [
      params.application_id,
      params.classification,
      params.risk_score,
      params.confidence_level,
      params.key_factors,
      params.explanation,
      params.decision_rationale,
      params.approval_score || null
    ]);

    return JSON.stringify({
      success: true,
      message: "Decision stored successfully",
      application_id: params.application_id
    });
  } finally {
    (conn as any).release?.();
  }
}

async function handleGetLoanDecision(application_id: string): Promise<string> {
  const connPool = pool || await initializeDatabase();
  const conn = await connPool.getConnection();

  try {
    const [rows] = await conn.execute(
      "SELECT * FROM loan_decisions WHERE application_id = ?",
      [application_id]
    );

    const records = rows as any[];

    if (records.length === 0) {
      return JSON.stringify({
        success: false,
        message: "No decision found",
        application_id
      });
    }

    const record = records[0];

    return JSON.stringify({
      success: true,
      data: {
        id: record.id,
        application_id: record.application_id,
        classification: record.classification,
        risk_score: record.risk_score,
        confidence_level: record.confidence_level,
        approval_score: record.approval_score,
        key_factors: JSON.parse(record.key_factors || "[]"),
        explanation: record.explanation,
        decision_rationale: JSON.parse(record.decision_rationale || "{}"),
        decision_timestamp: record.decision_timestamp,
        created_at: record.created_at,
        updated_timestamp: record.updated_timestamp
      }
    });
  } finally {
    (conn as any).release?.();
  }
}

async function handleAuditDecision(application_id: string): Promise<string> {
  const connPool = pool || await initializeDatabase();
  const conn = await connPool.getConnection();

  try {
    const [decisionRows] = await conn.execute(
      "SELECT * FROM loan_decisions WHERE application_id = ?",
      [application_id]
    );

    const decisions = decisionRows as any[];

    if (decisions.length === 0) {
      return JSON.stringify({
        success: false,
        message: "No decision found for audit",
        application_id
      });
    }

    const decision = decisions[0];

    let auditTrail = [];
    try {
      const [auditRows] = await conn.execute(
        `SELECT * FROM decision_audit_trail
         WHERE application_id = ?
         ORDER BY audit_timestamp DESC`,
        [application_id]
      );
      auditTrail = auditRows as any[];
    } catch {
      // Audit table might not exist, that's okay
    }

    const auditData = {
      application_id,
      current_decision: {
        classification: decision.classification,
        risk_score: decision.risk_score,
        confidence_level: decision.confidence_level,
        decision_timestamp: decision.decision_timestamp
      },
      audit_trail: auditTrail.map((entry: any) => ({
        timestamp: entry.audit_timestamp || entry.created_at,
        action: entry.action || "decision_created",
        actor: entry.actor || "system",
        notes: entry.notes
      })),
      revision_count: auditTrail.length + 1
    };

    return JSON.stringify({
      success: true,
      data: auditData
    });
  } finally {
    (conn as any).release?.();
  }
}

// Register tools
server.setRequestHandler(ListToolsRequestSchema, async () => ({
  tools: [
    getDecisionThresholdsTool,
    getLoanPoliciesTool,
    getHistoricalDecisionsTool,
    storeLoanDecisionTool,
    getLoanDecisionTool,
    auditDecisionTool
  ],
}));

// Handle tool calls
server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;

  try {
    let result: string;

    if (name === "get_decision_thresholds") {
      result = handleGetDecisionThresholds();
    } else if (name === "get_loan_policies") {
      result = handleGetLoanPolicies();
    } else if (name === "get_historical_decisions") {
      result = await handleGetHistoricalDecisions(args as any);
    } else if (name === "store_loan_decision") {
      result = await handleStoreLoanDecision(args as any);
    } else if (name === "get_loan_decision") {
      result = await handleGetLoanDecision((args as any).application_id);
    } else if (name === "audit_decision") {
      result = await handleAuditDecision((args as any).application_id);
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
    console.error("Decision Synthesis MCP initialized and ready");

    const transport = new StdioServerTransport();
    await server.connect(transport);
    console.error("Decision Synthesis MCP server connected");
  } catch (error) {
    console.error("Failed to start Decision Synthesis MCP:", error);
    process.exit(1);
  }
}

main();
