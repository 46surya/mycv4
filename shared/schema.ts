import { pgTable, text, serial, integer, timestamp, boolean, jsonb, varchar, index } from "drizzle-orm/pg-core";
import { createInsertSchema } from "drizzle-zod";
import { z } from "zod";
import { sql } from 'drizzle-orm';

export const agents = pgTable("agents", {
  id: serial("id").primaryKey(),
  name: text("name").notNull(),
  type: text("type").notNull(),
  version: text("version").notNull(),
  status: text("status").notNull(),
  owner: text("owner").notNull(),
  environment: text("environment").notNull(),
  domain: text("domain").default("General"),
  linkedTo: text("linked_to").array().notNull().default([]),
  endpoint: text("endpoint"),
  description: text("description"),
  createdAt: timestamp("created_at").defaultNow().notNull(),
});

export const insertAgentSchema = createInsertSchema(agents).omit({
  id: true,
  createdAt: true,
});

export type InsertAgent = z.infer<typeof insertAgentSchema>;
export type Agent = typeof agents.$inferSelect;

export const tools = pgTable("tools", {
  id: serial("id").primaryKey(),
  name: text("name").notNull(),
  type: text("type").notNull(),
  version: text("version").notNull(),
  status: text("status").notNull(),
  provider: text("provider").notNull(),
  endpoint: text("endpoint").notNull(),
  description: text("description"),
  createdAt: timestamp("created_at").defaultNow().notNull(),
});

export const insertToolSchema = createInsertSchema(tools).omit({
  id: true,
  createdAt: true,
});

export type InsertTool = z.infer<typeof insertToolSchema>;
export type Tool = typeof tools.$inferSelect;

// Session storage table for Replit Auth
// (IMPORTANT) This table is mandatory for Replit Auth, don't drop it.
export const sessions = pgTable(
  "sessions",
  {
    sid: varchar("sid").primaryKey(),
    sess: jsonb("sess").notNull(),
    expire: timestamp("expire").notNull(),
  },
  (table) => [index("IDX_session_expire").on(table.expire)],
);

// User storage table for Replit Auth
// (IMPORTANT) This table is mandatory for Replit Auth, don't drop it.
export const users = pgTable("users", {
  id: varchar("id").primaryKey().default(sql`gen_random_uuid()`),
  email: varchar("email").unique(),
  firstName: varchar("first_name"),
  lastName: varchar("last_name"),
  profileImageUrl: varchar("profile_image_url"),
  role: text("role").default("Viewer"),
  status: text("status").default("pending"), // pending, active, suspended
  approvedBy: varchar("approved_by"), // ID of user who approved
  approvedAt: timestamp("approved_at"),
  createdAt: timestamp("created_at").defaultNow(),
  updatedAt: timestamp("updated_at").defaultNow(),
});

export type UpsertUser = typeof users.$inferInsert;
export type User = typeof users.$inferSelect;

export const roles = pgTable("roles", {
  id: serial("id").primaryKey(),
  name: text("name").notNull().unique(),
  permissions: text("permissions").array().notNull(),
  userCount: integer("user_count").notNull().default(0),
  createdAt: timestamp("created_at").defaultNow().notNull(),
});

export const insertRoleSchema = createInsertSchema(roles).omit({
  id: true,
  createdAt: true,
});

export type InsertRole = z.infer<typeof insertRoleSchema>;
export type Role = typeof roles.$inferSelect;

export const traces = pgTable("traces", {
  id: serial("id").primaryKey(),
  traceId: text("trace_id").notNull().unique(),
  model: text("model").notNull(),
  status: text("status").notNull(),
  latency: integer("latency").notNull(),
  tokensInput: integer("tokens_input").notNull(),
  tokensOutput: integer("tokens_output").notNull(),
  tokensTotal: integer("tokens_total").notNull(),
  cost: integer("cost").notNull(),
  timestamp: timestamp("timestamp").defaultNow().notNull(),
  sessionId: text("session_id"),
  agentId: integer("agent_id"),
});

export const insertTraceSchema = createInsertSchema(traces).omit({
  id: true,
  timestamp: true,
});

export type InsertTrace = z.infer<typeof insertTraceSchema>;
export type Trace = typeof traces.$inferSelect;

export const workflows = pgTable("workflows", {
  id: serial("id").primaryKey(),
  name: text("name").notNull(),
  status: text("status").notNull(),
  description: text("description"),
  config: jsonb("config"),
  lastEdited: timestamp("last_edited").defaultNow().notNull(),
  createdBy: text("created_by").notNull(),
  createdAt: timestamp("created_at").defaultNow().notNull(),
});

export const insertWorkflowSchema = createInsertSchema(workflows).omit({
  id: true,
  createdAt: true,
  lastEdited: true,
});

export type InsertWorkflow = z.infer<typeof insertWorkflowSchema>;
export type Workflow = typeof workflows.$inferSelect;

export const financialRecords = pgTable("financial_records", {
  id: serial("id").primaryKey(),
  date: text("date").notNull(),
  spend: integer("spend").notNull(),
  requests: integer("requests").notNull(),
  model: text("model"),
  agentId: integer("agent_id"),
  createdAt: timestamp("created_at").defaultNow().notNull(),
});

export const insertFinancialRecordSchema = createInsertSchema(financialRecords).omit({
  id: true,
  createdAt: true,
});

export type InsertFinancialRecord = z.infer<typeof insertFinancialRecordSchema>;
export type FinancialRecord = typeof financialRecords.$inferSelect;

export const securityPolicies = pgTable("security_policies", {
  id: serial("id").primaryKey(),
  name: text("name").notNull(),
  type: text("type").notNull(),
  status: text("status").notNull(),
  description: text("description"),
  threshold: text("threshold"),
  createdAt: timestamp("created_at").defaultNow().notNull(),
  updatedAt: timestamp("updated_at").defaultNow().notNull(),
});

export const insertSecurityPolicySchema = createInsertSchema(securityPolicies).omit({
  id: true,
  createdAt: true,
  updatedAt: true,
});

export type InsertSecurityPolicy = z.infer<typeof insertSecurityPolicySchema>;
export type SecurityPolicy = typeof securityPolicies.$inferSelect;

export const securityLogs = pgTable("security_logs", {
  id: serial("id").primaryKey(),
  eventType: text("event_type").notNull(),
  severity: text("severity").notNull(),
  message: text("message").notNull(),
  source: text("source"),
  userId: text("user_id"),
  metadata: jsonb("metadata"),
  timestamp: timestamp("timestamp").defaultNow().notNull(),
});

export const insertSecurityLogSchema = createInsertSchema(securityLogs).omit({
  id: true,
  timestamp: true,
});

export type InsertSecurityLog = z.infer<typeof insertSecurityLogSchema>;
export type SecurityLog = typeof securityLogs.$inferSelect;

export const knowledgeDocuments = pgTable("knowledge_documents", {
  id: serial("id").primaryKey(),
  title: text("title").notNull(),
  content: text("content").notNull(),
  fileType: text("file_type").notNull(),
  fileSize: integer("file_size").notNull(),
  uploadedBy: text("uploaded_by").notNull(),
  tags: text("tags").array().default([]),
  createdAt: timestamp("created_at").defaultNow().notNull(),
});

export const insertKnowledgeDocumentSchema = createInsertSchema(knowledgeDocuments).omit({
  id: true,
  createdAt: true,
});

export type InsertKnowledgeDocument = z.infer<typeof insertKnowledgeDocumentSchema>;
export type KnowledgeDocument = typeof knowledgeDocuments.$inferSelect;

// Audit Logs table for compliance tracking
export const auditLogs = pgTable("audit_logs", {
  id: serial("id").primaryKey(),
  userId: text("user_id").notNull(),
  userName: text("user_name"),
  action: text("action").notNull(),
  resource: text("resource").notNull(),
  resourceId: text("resource_id"),
  details: jsonb("details"),
  ipAddress: text("ip_address"),
  userAgent: text("user_agent"),
  status: text("status").notNull().default("success"), // success, failure
  timestamp: timestamp("timestamp").defaultNow().notNull(),
});

export const insertAuditLogSchema = createInsertSchema(auditLogs).omit({
  id: true,
  timestamp: true,
});

export type InsertAuditLog = z.infer<typeof insertAuditLogSchema>;
export type AuditLog = typeof auditLogs.$inferSelect;

// Agent Health Status tracking
export const agentHealthStatus = pgTable("agent_health_status", {
  id: serial("id").primaryKey(),
  agentId: integer("agent_id").notNull(),
  status: text("status").notNull(), // healthy, degraded, down
  uptime: integer("uptime").notNull().default(0), // in seconds
  lastHeartbeat: timestamp("last_heartbeat").defaultNow().notNull(),
  errorCount: integer("error_count").notNull().default(0),
  avgResponseTime: integer("avg_response_time").notNull().default(0), // in ms
  successRate: integer("success_rate").notNull().default(100), // percentage
  metadata: jsonb("metadata"),
  updatedAt: timestamp("updated_at").defaultNow().notNull(),
});

export const insertAgentHealthStatusSchema = createInsertSchema(agentHealthStatus).omit({
  id: true,
  updatedAt: true,
});

export type InsertAgentHealthStatus = z.infer<typeof insertAgentHealthStatusSchema>;
export type AgentHealthStatus = typeof agentHealthStatus.$inferSelect;

// Business KPIs table for ROI tracking
export const businessKpis = pgTable("business_kpis", {
  id: serial("id").primaryKey(),
  date: text("date").notNull(),
  metricName: text("metric_name").notNull(), // hours_saved, customer_satisfaction, revenue_impact, etc.
  metricValue: integer("metric_value").notNull(),
  targetValue: integer("target_value"),
  agentId: integer("agent_id"),
  category: text("category").notNull(), // productivity, satisfaction, efficiency, revenue
  description: text("description"),
  createdAt: timestamp("created_at").defaultNow().notNull(),
});

export const insertBusinessKpiSchema = createInsertSchema(businessKpis).omit({
  id: true,
  createdAt: true,
});

export type InsertBusinessKpi = z.infer<typeof insertBusinessKpiSchema>;
export type BusinessKpi = typeof businessKpis.$inferSelect;

// Compliance Reports table
export const complianceReports = pgTable("compliance_reports", {
  id: serial("id").primaryKey(),
  reportType: text("report_type").notNull(), // soc2, iso27001, gdpr, hipaa
  generatedBy: text("generated_by").notNull(),
  startDate: text("start_date").notNull(),
  endDate: text("end_date").notNull(),
  status: text("status").notNull(), // passed, failed, warning
  findings: jsonb("findings"),
  recommendations: text("recommendations"),
  createdAt: timestamp("created_at").defaultNow().notNull(),
});

export const insertComplianceReportSchema = createInsertSchema(complianceReports).omit({
  id: true,
  createdAt: true,
});

export type InsertComplianceReport = z.infer<typeof insertComplianceReportSchema>;
export type ComplianceReport = typeof complianceReports.$inferSelect;
