import type { Express, Request, Response, NextFunction } from "express";
import { createServer, type Server } from "http";
import { storage } from "./storage";
import { setupAuth, isAuthenticated } from "./replitAuth";
import { hasPermission, type Permission } from "./rbac";
import {
  insertAgentSchema,
  insertToolSchema,
  insertRoleSchema,
  insertTraceSchema,
  insertWorkflowSchema,
  insertFinancialRecordSchema,
  insertSecurityPolicySchema,
  insertSecurityLogSchema,
  insertKnowledgeDocumentSchema,
  insertAuditLogSchema,
  insertAgentHealthStatusSchema,
  insertBusinessKpiSchema,
  insertComplianceReportSchema,
} from "@shared/schema";
import { requirePermission } from "./rbac";
import { proxyToMiddleware, proxyToAgents, getServicesStatus } from "./api-gateway";
import { logAuditEvent, AuditActions, AuditResources } from "./audit-logger";

export async function registerRoutes(app: Express): Promise<Server> {
  // Setup Replit Auth - blueprint:javascript_log_in_with_replit
  await setupAuth(app);

  // Auth user endpoint
  app.get('/api/auth/user', isAuthenticated, async (req: any, res) => {
    try {
      const userId = req.user.claims.sub;
      const claims = req.user.claims;
      console.log("[API] /api/auth/user called for userId:", userId);
      
      let user = await storage.getUser(userId);
      
      // Auto-provision user if they don't exist in storage yet
      if (!user) {
        console.log("[API] User not found in storage, auto-provisioning:", userId);
        user = await storage.upsertUser({
          id: claims.sub,
          email: claims.email,
          firstName: claims.first_name,
          lastName: claims.last_name,
          profileImageUrl: claims.profile_image_url,
        });
        console.log("[API] User auto-provisioned:", user);
      }
      
      // Synthesize name field from firstName and lastName for frontend
      const userWithName = {
        ...user,
        name: [user.firstName, user.lastName].filter(Boolean).join(' ') || null
      };
      res.json(userWithName);
    } catch (error) {
      console.error("Error fetching user:", error);
      res.status(500).json({ message: "Failed to fetch user" });
    }
  });
  app.get("/api/agents", isAuthenticated, requirePermission("VIEW_AGENTS"), async (req, res) => {
    try {
      const agents = await storage.getAgents();
      res.json(agents);
    } catch (error) {
      res.status(500).json({ error: "Failed to fetch agents" });
    }
  });

  app.get("/api/agents/:id", isAuthenticated, requirePermission("VIEW_AGENTS"), async (req, res) => {
    try {
      const agent = await storage.getAgent(parseInt(req.params.id));
      if (!agent) {
        return res.status(404).json({ error: "Agent not found" });
      }
      res.json(agent);
    } catch (error) {
      res.status(500).json({ error: "Failed to fetch agent" });
    }
  });

  app.post("/api/agents", isAuthenticated, requirePermission("CREATE_AGENT"), async (req, res) => {
    try {
      const validatedData = insertAgentSchema.parse(req.body);
      const agent = await storage.createAgent(validatedData);
      res.status(201).json(agent);
    } catch (error) {
      res.status(400).json({ error: "Invalid agent data" });
    }
  });

  app.patch("/api/agents/:id", isAuthenticated, requirePermission("UPDATE_AGENT"), async (req, res) => {
    try {
      const updateSchema = insertAgentSchema.partial();
      const validatedData = updateSchema.parse(req.body);
      const agent = await storage.updateAgent(parseInt(req.params.id), validatedData);
      if (!agent) {
        return res.status(404).json({ error: "Agent not found" });
      }
      res.json(agent);
    } catch (error) {
      res.status(500).json({ error: "Failed to update agent" });
    }
  });

  app.delete("/api/agents/:id", isAuthenticated, requirePermission("DELETE_AGENT"), async (req, res) => {
    try {
      const deleted = await storage.deleteAgent(parseInt(req.params.id));
      if (!deleted) {
        return res.status(404).json({ error: "Agent not found" });
      }
      res.status(204).send();
    } catch (error) {
      res.status(500).json({ error: "Failed to delete agent" });
    }
  });

  app.get("/api/tools", isAuthenticated, requirePermission("VIEW_TOOLS"), async (req, res) => {
    try {
      const tools = await storage.getTools();
      res.json(tools);
    } catch (error) {
      res.status(500).json({ error: "Failed to fetch tools" });
    }
  });

  app.get("/api/tools/:id", isAuthenticated, requirePermission("VIEW_TOOLS"), async (req, res) => {
    try {
      const tool = await storage.getTool(parseInt(req.params.id));
      if (!tool) {
        return res.status(404).json({ error: "Tool not found" });
      }
      res.json(tool);
    } catch (error) {
      res.status(500).json({ error: "Failed to fetch tool" });
    }
  });

  app.post("/api/tools", isAuthenticated, requirePermission("CREATE_TOOL"), async (req, res) => {
    try {
      const validatedData = insertToolSchema.parse(req.body);
      const tool = await storage.createTool(validatedData);
      res.status(201).json(tool);
    } catch (error) {
      res.status(400).json({ error: "Invalid tool data" });
    }
  });

  app.patch("/api/tools/:id", isAuthenticated, requirePermission("UPDATE_TOOL"), async (req, res) => {
    try {
      const tool = await storage.updateTool(parseInt(req.params.id), req.body);
      if (!tool) {
        return res.status(404).json({ error: "Tool not found" });
      }
      res.json(tool);
    } catch (error) {
      res.status(500).json({ error: "Failed to update tool" });
    }
  });

  app.delete("/api/tools/:id", isAuthenticated, requirePermission("DELETE_TOOL"), async (req, res) => {
    try {
      const deleted = await storage.deleteTool(parseInt(req.params.id));
      if (!deleted) {
        return res.status(404).json({ error: "Tool not found" });
      }
      res.status(204).send();
    } catch (error) {
      res.status(500).json({ error: "Failed to delete tool" });
    }
  });

  app.get("/api/users", isAuthenticated, requirePermission("VIEW_USERS"), async (req, res) => {
    try {
      const users = await storage.getUsers();
      res.json(users);
    } catch (error) {
      res.status(500).json({ error: "Failed to fetch users" });
    }
  });

  app.get("/api/users/:id", isAuthenticated, requirePermission("VIEW_USERS"), async (req, res) => {
    try {
      const user = await storage.getUser(req.params.id);
      if (!user) {
        return res.status(404).json({ error: "User not found" });
      }
      res.json(user);
    } catch (error) {
      res.status(500).json({ error: "Failed to fetch user" });
    }
  });

  // User creation is handled by auth via upsertUser
  // Keep PATCH and DELETE for admin management
  app.patch("/api/users/:id", isAuthenticated, requirePermission("UPDATE_USER_ROLE"), async (req, res) => {
    try {
      const user = await storage.updateUser(req.params.id, req.body);
      if (!user) {
        return res.status(404).json({ error: "User not found" });
      }
      res.json(user);
    } catch (error) {
      res.status(500).json({ error: "Failed to update user" });
    }
  });

  app.delete("/api/users/:id", isAuthenticated, requirePermission("DELETE_USER"), async (req, res) => {
    try {
      const deleted = await storage.deleteUser(req.params.id);
      if (!deleted) {
        return res.status(404).json({ error: "User not found" });
      }
      res.status(204).send();
    } catch (error) {
      res.status(500).json({ error: "Failed to delete user" });
    }
  });

  app.get("/api/users/pending", isAuthenticated, requirePermission("VIEW_USERS"), async (req, res) => {
    try {
      const pendingUsers = await storage.getPendingUsers();
      res.json(pendingUsers);
    } catch (error) {
      res.status(500).json({ error: "Failed to fetch pending users" });
    }
  });

  app.post("/api/users/:id/approve", isAuthenticated, requirePermission("APPROVE_USER"), async (req: any, res) => {
    try {
      const userId = req.user?.claims?.sub;
      if (!userId) {
        return res.status(401).json({ error: "Unauthorized" });
      }
      
      const approvedUser = await storage.approveUser(req.params.id, userId);
      if (!approvedUser) {
        return res.status(404).json({ error: "User not found" });
      }
      
      res.json(approvedUser);
    } catch (error) {
      res.status(500).json({ error: "Failed to approve user" });
    }
  });

  app.get("/api/roles", isAuthenticated, requirePermission("VIEW_ROLES"), async (req, res) => {
    try {
      const roles = await storage.getRoles();
      res.json(roles);
    } catch (error) {
      res.status(500).json({ error: "Failed to fetch roles" });
    }
  });

  app.get("/api/roles/:id", isAuthenticated, requirePermission("VIEW_ROLES"), async (req, res) => {
    try {
      const role = await storage.getRole(parseInt(req.params.id));
      if (!role) {
        return res.status(404).json({ error: "Role not found" });
      }
      res.json(role);
    } catch (error) {
      res.status(500).json({ error: "Failed to fetch role" });
    }
  });

  app.post("/api/roles", isAuthenticated, requirePermission("CREATE_ROLE"), async (req, res) => {
    try {
      const validatedData = insertRoleSchema.parse(req.body);
      const role = await storage.createRole(validatedData);
      res.status(201).json(role);
    } catch (error) {
      res.status(400).json({ error: "Invalid role data" });
    }
  });

  app.patch("/api/roles/:id", isAuthenticated, requirePermission("UPDATE_ROLE"), async (req, res) => {
    try {
      const role = await storage.updateRole(parseInt(req.params.id), req.body);
      if (!role) {
        return res.status(404).json({ error: "Role not found" });
      }
      res.json(role);
    } catch (error) {
      res.status(500).json({ error: "Failed to update role" });
    }
  });

  app.delete("/api/roles/:id", isAuthenticated, requirePermission("DELETE_ROLE"), async (req, res) => {
    try {
      const deleted = await storage.deleteRole(parseInt(req.params.id));
      if (!deleted) {
        return res.status(404).json({ error: "Role not found" });
      }
      res.status(204).send();
    } catch (error) {
      res.status(500).json({ error: "Failed to delete role" });
    }
  });

  app.get("/api/traces", isAuthenticated, requirePermission("VIEW_TECHOPS"), async (req, res) => {
    try {
      const { model, status } = req.query;
      const filters: { model?: string; status?: string } = {};
      if (model) filters.model = model as string;
      if (status) filters.status = status as string;

      const traces = await storage.getTraces(filters);
      res.json(traces);
    } catch (error) {
      res.status(500).json({ error: "Failed to fetch traces" });
    }
  });

  app.get("/api/traces/:id", isAuthenticated, requirePermission("VIEW_TECHOPS"), async (req, res) => {
    try {
      const trace = await storage.getTrace(parseInt(req.params.id));
      if (!trace) {
        return res.status(404).json({ error: "Trace not found" });
      }
      res.json(trace);
    } catch (error) {
      res.status(500).json({ error: "Failed to fetch trace" });
    }
  });

  app.post("/api/traces", isAuthenticated, requirePermission("VIEW_TECHOPS"), async (req, res) => {
    try {
      const validatedData = insertTraceSchema.parse(req.body);
      const trace = await storage.createTrace(validatedData);
      res.status(201).json(trace);
    } catch (error) {
      res.status(400).json({ error: "Invalid trace data" });
    }
  });

  app.get("/api/workflows", isAuthenticated, requirePermission("VIEW_WORKFLOWS"), async (req, res) => {
    try {
      const workflows = await storage.getWorkflows();
      res.json(workflows);
    } catch (error) {
      res.status(500).json({ error: "Failed to fetch workflows" });
    }
  });

  app.get("/api/workflows/:id", isAuthenticated, requirePermission("VIEW_WORKFLOWS"), async (req, res) => {
    try {
      const workflow = await storage.getWorkflow(parseInt(req.params.id));
      if (!workflow) {
        return res.status(404).json({ error: "Workflow not found" });
      }
      res.json(workflow);
    } catch (error) {
      res.status(500).json({ error: "Failed to fetch workflow" });
    }
  });

  app.post("/api/workflows", isAuthenticated, requirePermission("CREATE_WORKFLOW"), async (req, res) => {
    try {
      const validatedData = insertWorkflowSchema.parse(req.body);
      const workflow = await storage.createWorkflow(validatedData);
      res.status(201).json(workflow);
    } catch (error) {
      res.status(400).json({ error: "Invalid workflow data" });
    }
  });

  app.patch("/api/workflows/:id", isAuthenticated, requirePermission("UPDATE_WORKFLOW"), async (req, res) => {
    try {
      const workflow = await storage.updateWorkflow(parseInt(req.params.id), req.body);
      if (!workflow) {
        return res.status(404).json({ error: "Workflow not found" });
      }
      res.json(workflow);
    } catch (error) {
      res.status(500).json({ error: "Failed to update workflow" });
    }
  });

  app.delete("/api/workflows/:id", isAuthenticated, requirePermission("DELETE_WORKFLOW"), async (req, res) => {
    try {
      const deleted = await storage.deleteWorkflow(parseInt(req.params.id));
      if (!deleted) {
        return res.status(404).json({ error: "Workflow not found" });
      }
      res.status(204).send();
    } catch (error) {
      res.status(500).json({ error: "Failed to delete workflow" });
    }
  });

  app.get("/api/financial-records", isAuthenticated, requirePermission("VIEW_FINOPS"), async (req, res) => {
    try {
      const { start, end } = req.query;
      const dateRange = start && end ? { start: start as string, end: end as string } : undefined;
      const records = await storage.getFinancialRecords(dateRange);
      res.json(records);
    } catch (error) {
      res.status(500).json({ error: "Failed to fetch financial records" });
    }
  });

  app.post("/api/financial-records", isAuthenticated, requirePermission("VIEW_FINOPS"), async (req, res) => {
    try {
      const validatedData = insertFinancialRecordSchema.parse(req.body);
      const record = await storage.createFinancialRecord(validatedData);
      res.status(201).json(record);
    } catch (error) {
      res.status(400).json({ error: "Invalid financial record data" });
    }
  });

  app.post("/api/ai-agents/summarize", isAuthenticated, requirePermission("VIEW_AGENTS"), async (req, res) => {
    try {
      const { summarizeText } = await import("./ai-agents");
      const result = await summarizeText(req.body);
      
      // Store trace record
      await storage.createTrace({
        traceId: `trace-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
        model: result.usage.model,
        status: "success",
        latency: result.usage.latencyMs,
        tokensInput: result.usage.promptTokens,
        tokensOutput: result.usage.completionTokens,
        tokensTotal: result.usage.totalTokens,
        cost: Math.round(result.usage.cost * 100), // Convert to cents
      });
      
      // Store financial record
      await storage.createFinancialRecord({
        date: new Date().toISOString().split('T')[0],
        spend: Math.round(result.usage.cost * 100), // Convert to cents
        requests: 1,
        model: result.usage.model,
      });
      
      res.json(result);
    } catch (error: any) {
      res.status(500).json({ error: error.message || "Text summarization failed" });
    }
  });

  app.post("/api/ai-agents/analyze-document", isAuthenticated, requirePermission("VIEW_DOCUMENTS"), async (req, res) => {
    try {
      const { analyzeDocument } = await import("./ai-agents");
      const result = await analyzeDocument(req.body);
      
      // Store trace record
      await storage.createTrace({
        traceId: `trace-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
        model: result.usage.model,
        status: "success",
        latency: result.usage.latencyMs,
        tokensInput: result.usage.promptTokens,
        tokensOutput: result.usage.completionTokens,
        tokensTotal: result.usage.totalTokens,
        cost: Math.round(result.usage.cost * 100), // Convert to cents
      });
      
      // Store financial record
      await storage.createFinancialRecord({
        date: new Date().toISOString().split('T')[0],
        spend: Math.round(result.usage.cost * 100), // Convert to cents
        requests: 1,
        model: result.usage.model,
      });
      
      res.json(result);
    } catch (error: any) {
      res.status(500).json({ error: error.message || "Document analysis failed" });
    }
  });

  app.post("/api/ai-agents/process-email", isAuthenticated, requirePermission("VIEW_AGENTS"), async (req, res) => {
    try {
      const { processEmail } = await import("./ai-agents");
      const result = await processEmail(req.body);
      
      // Store trace record
      await storage.createTrace({
        traceId: `trace-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`,
        model: result.usage.model,
        status: "success",
        latency: result.usage.latencyMs,
        tokensInput: result.usage.promptTokens,
        tokensOutput: result.usage.completionTokens,
        tokensTotal: result.usage.totalTokens,
        cost: Math.round(result.usage.cost * 100), // Convert to cents
      });
      
      // Store financial record
      await storage.createFinancialRecord({
        date: new Date().toISOString().split('T')[0],
        spend: Math.round(result.usage.cost * 100), // Convert to cents
        requests: 1,
        model: result.usage.model,
      });
      
      res.json(result);
    } catch (error: any) {
      res.status(500).json({ error: error.message || "Email processing failed" });
    }
  });

  // Orchestration endpoint - Let's do it!
  app.post("/api/orchestrate", isAuthenticated, requirePermission("CREATE_AGENT"), async (req, res) => {
    try {
      const { prompt } = req.body;
      
      if (!prompt || typeof prompt !== "string") {
        return res.status(400).json({ error: "Prompt is required" });
      }

      const { orchestrateAgents } = await import("./orchestrator");
      const result = await orchestrateAgents(storage, prompt);
      
      res.json(result);
    } catch (error: any) {
      console.error("Orchestration error:", error);
      res.status(500).json({ error: error.message || "Orchestration failed" });
    }
  });

  // Security Policies
  app.get("/api/security-policies", isAuthenticated, requirePermission("VIEW_POLICIES"), async (req, res) => {
    try {
      const policies = await storage.getSecurityPolicies();
      res.json(policies);
    } catch (error) {
      res.status(500).json({ error: "Failed to fetch security policies" });
    }
  });

  app.post("/api/security-policies", isAuthenticated, requirePermission("CREATE_POLICY"), async (req, res) => {
    try {
      const validatedData = insertSecurityPolicySchema.parse(req.body);
      const policy = await storage.createSecurityPolicy(validatedData);
      res.status(201).json(policy);
    } catch (error) {
      res.status(400).json({ error: "Invalid policy data" });
    }
  });

  app.patch("/api/security-policies/:id", isAuthenticated, requirePermission("UPDATE_POLICY"), async (req, res) => {
    try {
      const policy = await storage.updateSecurityPolicy(parseInt(req.params.id), req.body);
      if (!policy) {
        return res.status(404).json({ error: "Policy not found" });
      }
      res.json(policy);
    } catch (error) {
      res.status(500).json({ error: "Failed to update policy" });
    }
  });

  app.delete("/api/security-policies/:id", isAuthenticated, requirePermission("DELETE_POLICY"), async (req, res) => {
    try {
      const deleted = await storage.deleteSecurityPolicy(parseInt(req.params.id));
      if (!deleted) {
        return res.status(404).json({ error: "Policy not found" });
      }
      res.status(204).send();
    } catch (error) {
      res.status(500).json({ error: "Failed to delete policy" });
    }
  });

  // Security Logs
  app.get("/api/security-logs", isAuthenticated, requirePermission("VIEW_SECURITY_LOGS"), async (req, res) => {
    try {
      const filters = {
        severity: req.query.severity as string | undefined,
        eventType: req.query.eventType as string | undefined,
      };
      const logs = await storage.getSecurityLogs(filters);
      res.json(logs);
    } catch (error) {
      res.status(500).json({ error: "Failed to fetch security logs" });
    }
  });

  app.post("/api/security-logs", isAuthenticated, requirePermission("VIEW_SECURITY_LOGS"), async (req, res) => {
    try {
      const validatedData = insertSecurityLogSchema.parse(req.body);
      const log = await storage.createSecurityLog(validatedData);
      res.status(201).json(log);
    } catch (error) {
      res.status(400).json({ error: "Invalid log data" });
    }
  });

  // Knowledge Base Documents
  app.get("/api/knowledge-documents", isAuthenticated, requirePermission("VIEW_DOCUMENTS"), async (req, res) => {
    try {
      const search = req.query.search as string | undefined;
      const documents = await storage.getKnowledgeDocuments(search);
      res.json(documents);
    } catch (error) {
      res.status(500).json({ error: "Failed to fetch documents" });
    }
  });

  app.post("/api/knowledge-documents", isAuthenticated, requirePermission("UPLOAD_DOCUMENT"), async (req, res) => {
    try {
      const validatedData = insertKnowledgeDocumentSchema.parse(req.body);
      const document = await storage.createKnowledgeDocument(validatedData);
      res.status(201).json(document);
    } catch (error) {
      res.status(400).json({ error: "Invalid document data" });
    }
  });

  app.delete("/api/knowledge-documents/:id", isAuthenticated, requirePermission("DELETE_DOCUMENT"), async (req, res) => {
    try {
      const deleted = await storage.deleteKnowledgeDocument(parseInt(req.params.id));
      if (!deleted) {
        return res.status(404).json({ error: "Document not found" });
      }
      res.status(204).send();
    } catch (error) {
      res.status(500).json({ error: "Failed to delete document" });
    }
  });

  app.get("/api/stats", async (req, res) => {
    try {
      const agents = await storage.getAgents();
      const traces = await storage.getTraces();
      const workflows = await storage.getWorkflows();
      const financialRecords = await storage.getFinancialRecords();
      const kpis = await storage.getBusinessKpis();

      // Calculate real metrics from stored data (all costs are in cents in DB)
      const totalSpend = financialRecords.reduce((sum, record) => sum + (record.spend || 0), 0);
      const totalRequests = financialRecords.reduce((sum, record) => sum + (record.requests || 0), 0);
      const totalTokens = traces.reduce((sum, trace) => sum + (trace.tokensTotal || 0), 0);
      
      const activeAgents = agents.filter(a => a.status === "active").length;
      const activeWorkflows = workflows.filter(w => w.status === "active").length;

      const avgLatency = traces.length > 0 
        ? Math.round(traces.reduce((sum, t) => sum + (t.latency || 0), 0) / traces.length)
        : 0;

      const avgCostPerRequest = totalRequests > 0 
        ? (totalSpend / 100 / totalRequests).toFixed(4) // Convert cents to dollars
        : "0.0000";

      // TechOps specific metrics
      const successfulTraces = traces.filter(t => t.status === "success").length;
      const successRate = traces.length > 0 
        ? ((successfulTraces / traces.length) * 100).toFixed(1)
        : "0.0";
      
      // Count unique sessions for conversations
      const uniqueSessions = new Set(traces.map(t => t.sessionId).filter(Boolean)).size;

      // ROI Calculations - Calculate cost savings
      const hoursSavedKpis = kpis.filter(k => k.metricName === 'hours_saved');
      const totalHoursSaved = hoursSavedKpis.reduce((sum, kpi) => sum + kpi.metricValue, 0);
      const avgHourlyRate = 50; // $50/hour average
      const costSavings = totalHoursSaved * avgHourlyRate;

      res.json({
        totalSpend: totalSpend / 100, // Convert cents to dollars for response
        totalRequests,
        totalTokens,
        avgCost: avgCostPerRequest,
        avgCostPerRequest,
        activeAgents,
        totalAgents: agents.length,
        avgLatency,
        activeWorkflows,
        successRate,
        totalConversations: uniqueSessions,
        totalHoursSaved,
        costSavings,
        roi: totalSpend > 0 ? ((costSavings / (totalSpend / 100)) * 100).toFixed(1) : "0.0",
      });
    } catch (error) {
      res.status(500).json({ error: "Failed to fetch stats" });
    }
  });

  // ===================================================================
  // AUDIT LOGS API
  // ===================================================================
  
  // SECURITY: Audit logs are read-only for compliance admins
  app.get("/api/audit-logs", isAuthenticated, requirePermission("VIEW_SECURITY"), async (req, res) => {
    try {
      const { userId, action, resource } = req.query;
      const logs = await storage.getAuditLogs({
        userId: userId as string,
        action: action as string,
        resource: resource as string,
      });
      res.json(logs);
    } catch (error) {
      res.status(500).json({ error: "Failed to fetch audit logs" });
    }
  });

  // SECURITY: Audit log creation is INTERNAL ONLY - not exposed to clients
  // This endpoint is disabled for security. Audit logs are created server-side only.
  // To create audit logs, use the internal createAuditLog() function from server code.

  // ===================================================================
  // AGENT HEALTH STATUS API
  // ===================================================================

  app.get("/api/agent-health-status", isAuthenticated, async (req, res) => {
    try {
      const agentId = req.query.agentId ? parseInt(req.query.agentId as string) : undefined;
      const statuses = await storage.getAgentHealthStatus(agentId);
      res.json(statuses);
    } catch (error) {
      res.status(500).json({ error: "Failed to fetch agent health status" });
    }
  });

  app.put("/api/agent-health-status/:agentId", isAuthenticated, async (req, res) => {
    try {
      const agentId = parseInt(req.params.agentId);
      const validatedData = insertAgentHealthStatusSchema.parse(req.body);
      const status = await storage.updateAgentHealthStatus(agentId, validatedData);
      if (!status) {
        return res.status(404).json({ error: "Agent not found" });
      }
      res.json(status);
    } catch (error) {
      res.status(400).json({ error: "Invalid health status data" });
    }
  });

  // ===================================================================
  // BUSINESS KPIs API
  // ===================================================================

  app.get("/api/business-kpis", isAuthenticated, async (req, res) => {
    try {
      const { category, date } = req.query;
      const kpis = await storage.getBusinessKpis({
        category: category as string,
        date: date as string,
      });
      res.json(kpis);
    } catch (error) {
      res.status(500).json({ error: "Failed to fetch business KPIs" });
    }
  });

  app.post("/api/business-kpis", isAuthenticated, requirePermission("MANAGE_AGENTS"), async (req, res) => {
    try {
      const validatedData = insertBusinessKpiSchema.parse(req.body);
      const kpi = await storage.createBusinessKpi(validatedData);
      res.status(201).json(kpi);
    } catch (error) {
      res.status(400).json({ error: "Invalid business KPI data" });
    }
  });

  // ===================================================================
  // COMPLIANCE REPORTS API
  // ===================================================================

  app.get("/api/compliance-reports", isAuthenticated, requirePermission("VIEW_SECURITY"), async (req, res) => {
    try {
      const type = req.query.type as string;
      const reports = await storage.getComplianceReports(type);
      res.json(reports);
    } catch (error) {
      res.status(500).json({ error: "Failed to fetch compliance reports" });
    }
  });

  app.post("/api/compliance-reports", isAuthenticated, requirePermission("MANAGE_SECURITY"), async (req, res) => {
    try {
      const validatedData = insertComplianceReportSchema.parse(req.body);
      const report = await storage.createComplianceReport(validatedData);
      res.status(201).json(report);
    } catch (error) {
      res.status(400).json({ error: "Invalid compliance report data" });
    }
  });

  // ===================================================================
  // MICROSERVICES API GATEWAY ROUTES
  // ===================================================================
  
  // Service status endpoint
  app.get("/api/services/status", isAuthenticated, getServicesStatus);

  // Proxy to pmiddleware (Python FastAPI) - Advanced RBAC, Tenant Management
  // Routes: /api/middleware/*
  app.use("/api/middleware", isAuthenticated, proxyToMiddleware);

  // Proxy to pagents (Python AI Agents) - Advanced AI Agent Orchestration
  // Routes: /api/agents-service/*
  app.use("/api/agents-service", isAuthenticated, proxyToAgents);

  const httpServer = createServer(app);

  return httpServer;
}
