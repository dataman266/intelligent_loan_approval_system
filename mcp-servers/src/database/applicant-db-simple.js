#!/usr/bin/env node

const mysql = require('mysql2/promise');

// Simple MCP server for applicant database
class ApplicantDBServer {
  constructor() {
    this.pool = null;
    this.db_config = {
      host: process.env.DB_HOST || 'localhost',
      user: process.env.DB_USER || 'root',
      password: process.env.DB_PASSWORD || 'Tek@12345',
      database: process.env.DB_NAME || 'test_db',
      port: parseInt(process.env.DB_PORT || '3306'),
      waitForConnections: true,
      connectionLimit: 10,
      queueLimit: 0
    };
  }

  async initialize() {
    this.pool = mysql.createPool(this.db_config);
    console.error('[Applicant DB MCP] Server initialized');
  }

  async createApplication(data) {
    const conn = await this.pool.getConnection();
    try {
      await conn.execute(
        `INSERT INTO loan_applications (
          application_id, application_number, applicant_id, age, income,
          employment_type, credit_score, loan_amount, tenure_months,
          existing_liabilities, location, status, approval_probability,
          approval_reason, application_timestamp
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, NOW())`,
        [
          data.applicant_id, `APP-${data.applicant_id}`, data.applicant_id,
          data.age, data.income, data.employment_type, data.credit_score,
          data.loan_amount, data.tenure_months, data.existing_liabilities,
          data.location, data.status || 'pending', data.approval_probability || 0,
          data.approval_reason || ''
        ]
      );
      return { success: true, application_id: data.applicant_id };
    } finally {
      conn.release();
    }
  }

  async listApplications(filters = {}) {
    const conn = await this.pool.getConnection();
    try {
      let query = 'SELECT * FROM loan_applications WHERE (is_deleted IS NULL OR is_deleted = FALSE)';
      const params = [];

      if (filters.status) {
        query += ' AND status = ?';
        params.push(filters.status);
      }

      query += ' ORDER BY application_timestamp DESC LIMIT ? OFFSET ?';
      params.push(filters.limit || 50, filters.offset || 0);

      const [rows] = await conn.execute(query, params);
      return { success: true, data: rows };
    } finally {
      conn.release();
    }
  }

  async updateApplication(application_id, updates) {
    const conn = await this.pool.getConnection();
    try {
      let query = 'UPDATE loan_applications SET updated_timestamp = NOW()';
      const params = [];

      if (updates.status) {
        query += ', status = ?';
        params.push(updates.status);
      }
      if (updates.approval_reason !== undefined) {
        query += ', approval_reason = ?';
        params.push(updates.approval_reason);
      }

      query += ' WHERE application_id = ?';
      params.push(application_id);

      await conn.execute(query, params);
      return { success: true };
    } finally {
      conn.release();
    }
  }
}

// Main server
async function main() {
  const server = new ApplicantDBServer();
  await server.initialize();

  console.error('[Applicant DB MCP] Server ready on stdio');
  console.error('[Applicant DB MCP] Database: ' + server.db_config.database);

  // Keep server alive
  setInterval(() => {}, 1000);
}

main().catch(err => {
  console.error('Server error:', err);
  process.exit(1);
});

module.exports = { ApplicantDBServer };
