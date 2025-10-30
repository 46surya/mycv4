import {
  type Agent,
  type InsertAgent,
  type Tool,
  type InsertTool,
  type User,
  type UpsertUser,
  type Role,
  type InsertRole,
  type Trace,
  type InsertTrace,
  type Workflow,
  type InsertWorkflow,
  type FinancialRecord,
  type InsertFinancialRecord,
  type SecurityPolicy,
  type InsertSecurityPolicy,
  type SecurityLog,
  type InsertSecurityLog,
  type KnowledgeDocument,
  type InsertKnowledgeDocument,
  type AuditLog,
  type InsertAuditLog,
  type AgentHealthStatus,
  type InsertAgentHealthStatus,
  type BusinessKpi,
  type InsertBusinessKpi,
  type ComplianceReport,
  type InsertComplianceReport,
} from "@shared/schema";

export interface IStorage {
  getAgents(): Promise<Agent[]>;
  getAgent(id: number): Promise<Agent | undefined>;
  createAgent(agent: InsertAgent): Promise<Agent>;
  updateAgent(id: number, agent: Partial<InsertAgent>): Promise<Agent | undefined>;
  deleteAgent(id: number): Promise<boolean>;

  getTools(): Promise<Tool[]>;
  getTool(id: number): Promise<Tool | undefined>;
  createTool(tool: InsertTool): Promise<Tool>;
  updateTool(id: number, tool: Partial<InsertTool>): Promise<Tool | undefined>;
  deleteTool(id: number): Promise<boolean>;

  // User operations for Replit Auth - blueprint:javascript_log_in_with_replit
  getUsers(): Promise<User[]>;
  getUser(id: string): Promise<User | undefined>;
  getUserByEmail(email: string): Promise<User | undefined>;
  upsertUser(user: UpsertUser): Promise<User>;
  updateUser(id: string, user: Partial<UpsertUser>): Promise<User | undefined>;
  deleteUser(id: string): Promise<boolean>;
  approveUser(userId: string, approvedBy: string): Promise<User | undefined>;
  getPendingUsers(): Promise<User[]>;

  getRoles(): Promise<Role[]>;
  getRole(id: number): Promise<Role | undefined>;
  createRole(role: InsertRole): Promise<Role>;
  updateRole(id: number, role: Partial<InsertRole>): Promise<Role | undefined>;
  deleteRole(id: number): Promise<boolean>;

  getTraces(filters?: { model?: string; status?: string }): Promise<Trace[]>;
  getTrace(id: number): Promise<Trace | undefined>;
  createTrace(trace: InsertTrace): Promise<Trace>;

  getWorkflows(): Promise<Workflow[]>;
  getWorkflow(id: number): Promise<Workflow | undefined>;
  createWorkflow(workflow: InsertWorkflow): Promise<Workflow>;
  updateWorkflow(id: number, workflow: Partial<InsertWorkflow>): Promise<Workflow | undefined>;
  deleteWorkflow(id: number): Promise<boolean>;

  getFinancialRecords(dateRange?: { start: string; end: string }): Promise<FinancialRecord[]>;
  createFinancialRecord(record: InsertFinancialRecord): Promise<FinancialRecord>;

  getSecurityPolicies(): Promise<SecurityPolicy[]>;
  createSecurityPolicy(policy: InsertSecurityPolicy): Promise<SecurityPolicy>;
  updateSecurityPolicy(id: number, policy: Partial<InsertSecurityPolicy>): Promise<SecurityPolicy | undefined>;
  deleteSecurityPolicy(id: number): Promise<boolean>;

  getSecurityLogs(filters?: { severity?: string; eventType?: string }): Promise<SecurityLog[]>;
  createSecurityLog(log: InsertSecurityLog): Promise<SecurityLog>;

  getKnowledgeDocuments(search?: string): Promise<KnowledgeDocument[]>;
  createKnowledgeDocument(doc: InsertKnowledgeDocument): Promise<KnowledgeDocument>;
  deleteKnowledgeDocument(id: number): Promise<boolean>;

  getAuditLogs(filters?: { userId?: string; action?: string; resource?: string }): Promise<AuditLog[]>;
  createAuditLog(log: InsertAuditLog): Promise<AuditLog>;

  getAgentHealthStatus(agentId?: number): Promise<AgentHealthStatus[]>;
  updateAgentHealthStatus(agentId: number, status: Partial<InsertAgentHealthStatus>): Promise<AgentHealthStatus | undefined>;

  getBusinessKpis(filters?: { category?: string; date?: string }): Promise<BusinessKpi[]>;
  createBusinessKpi(kpi: InsertBusinessKpi): Promise<BusinessKpi>;

  getComplianceReports(type?: string): Promise<ComplianceReport[]>;
  createComplianceReport(report: InsertComplianceReport): Promise<ComplianceReport>;
}

export class MemStorage implements IStorage {
  private agents: Map<number, Agent> = new Map();
  private tools: Map<number, Tool> = new Map();
  private users: Map<string, User> = new Map();
  private roles: Map<number, Role> = new Map();
  private traces: Map<number, Trace> = new Map();
  private workflows: Map<number, Workflow> = new Map();
  private financialRecords: Map<number, FinancialRecord> = new Map();
  private securityPolicies: Map<number, SecurityPolicy> = new Map();
  private securityLogs: Map<number, SecurityLog> = new Map();
  private knowledgeDocuments: Map<number, KnowledgeDocument> = new Map();
  private auditLogs: Map<number, AuditLog> = new Map();
  private agentHealthStatus: Map<number, AgentHealthStatus> = new Map();
  private businessKpis: Map<number, BusinessKpi> = new Map();
  private complianceReports: Map<number, ComplianceReport> = new Map();
  private nextId = {
    agent: 1,
    tool: 1,
    role: 1,
    trace: 1,
    workflow: 1,
    financialRecord: 1,
    securityPolicy: 1,
    securityLog: 1,
    knowledgeDocument: 1,
    auditLog: 1,
    agentHealthStatus: 1,
    businessKpi: 1,
    complianceReport: 1,
  };

  constructor() {
    this.seedData();
    this.ensureSuperUser();
  }

  private seedData() {
    const defaultAgents: Agent[] = [
      {
        id: this.nextId.agent++,
        name: "Code Conversion Agent",
        type: "Sub Agent",
        version: "v2.1.0",
        status: "success",
        owner: "Platform Team",
        environment: "Azure Foundry",
        domain: "Development",
        linkedTo: ["Super Agent Alpha"],
        endpoint: "https://agent-001.example.com",
        description: "Converts code between programming languages",
        createdAt: new Date(),
      },
      {
        id: this.nextId.agent++,
        name: "Jarvis Agent",
        type: "Sub Agent",
        version: "v1.5.2",
        status: "success",
        owner: "ML Team",
        environment: "Azure Foundry",
        domain: "AI Assistant",
        linkedTo: ["Super Agent Alpha", "Super Agent Beta"],
        endpoint: "https://agent-002.example.com",
        description: "General purpose AI assistant",
        createdAt: new Date(),
      },
      {
        id: this.nextId.agent++,
        name: "Super Agent Alpha",
        type: "Super Agent",
        version: "v3.0.1",
        status: "success",
        owner: "Platform Team",
        environment: "PHTN.AI",
        domain: "Orchestration",
        linkedTo: [],
        endpoint: "https://agent-003.example.com",
        description: "Main orchestration agent",
        createdAt: new Date(),
      },
      {
        id: this.nextId.agent++,
        name: "Text Summarizer Agent",
        type: "Sub Agent",
        version: "v1.0.0",
        status: "success",
        owner: "AI Team",
        environment: "Azure Foundry",
        domain: "Content Processing",
        linkedTo: ["Super Agent Alpha"],
        endpoint: "/api/ai-agents/summarize",
        description: "AI-powered text summarization using GPT-4. Condenses long text content while preserving key information and context.",
        createdAt: new Date(),
      },
      {
        id: this.nextId.agent++,
        name: "Document Analyzer Agent",
        type: "Sub Agent",
        version: "v1.0.0",
        status: "success",
        owner: "AI Team",
        environment: "Azure Foundry",
        domain: "Document Processing",
        linkedTo: ["Super Agent Alpha"],
        endpoint: "/api/ai-agents/analyze-document",
        description: "AI-powered document analysis for Excel, Word, and text files. Extracts insights, key points, sentiment, and action items from documents.",
        createdAt: new Date(),
      },
      {
        id: this.nextId.agent++,
        name: "Email Assistant Agent",
        type: "Sub Agent",
        version: "v1.0.0",
        status: "success",
        owner: "AI Team",
        environment: "Azure Foundry",
        domain: "Email Processing",
        linkedTo: ["Super Agent Alpha"],
        endpoint: "/api/ai-agents/process-email",
        description: "AI-powered email processing assistant. Categorizes emails, assigns priority, generates summaries, and suggests actions based on email content.",
        createdAt: new Date(),
      },
    ];

    const defaultTools: Tool[] = [
      {
        id: this.nextId.tool++,
        name: "GitHub Repository",
        type: "Tool Agent",
        version: "v1.0.0",
        status: "active",
        provider: "GitHub",
        endpoint: "api.github.com",
        description: "GitHub API integration",
        createdAt: new Date(),
      },
      {
        id: this.nextId.tool++,
        name: "Jira Collaboration",
        type: "Tool Agent",
        version: "v2.3.1",
        status: "active",
        provider: "Atlassian",
        endpoint: "api.atlassian.com",
        description: "Jira project management integration",
        createdAt: new Date(),
      },
      {
        id: this.nextId.tool++,
        name: "Slack Messenger",
        type: "Tool Agent",
        version: "v1.8.0",
        status: "deprecated",
        provider: "Slack",
        endpoint: "slack.com/api",
        description: "Slack messaging integration",
        createdAt: new Date(),
      },
    ];

    const defaultUsers: User[] = [
      {
        id: "user-1",
        email: "sarah.johnson@company.com",
        firstName: "Sarah",
        lastName: "Johnson",
        profileImageUrl: null,
        role: "Admin",
        status: "Active",
        approvedBy: "system",
        approvedAt: new Date(),
        createdAt: new Date(),
        updatedAt: new Date(),
      },
      {
        id: "user-2",
        email: "michael.chen@company.com",
        firstName: "Michael",
        lastName: "Chen",
        profileImageUrl: null,
        role: "Engineer",
        status: "Active",
        approvedBy: "system",
        approvedAt: new Date(),
        createdAt: new Date(),
        updatedAt: new Date(),
      },
      {
        id: "user-3",
        email: "emma.williams@company.com",
        firstName: "Emma",
        lastName: "Williams",
        profileImageUrl: null,
        role: "Viewer",
        status: "Active",
        approvedBy: "system",
        approvedAt: new Date(),
        createdAt: new Date(),
        updatedAt: new Date(),
      },
    ];

    const allUsers = Array.from(this.users.values());
    const countUsersByRole = (roleName: string) => allUsers.filter(u => u.role === roleName).length;

    const defaultRoles: Role[] = [
      {
        id: this.nextId.role++,
        name: "Admin",
        permissions: ["Full Access", "User Management", "Agent Management", "Security Configuration", "Financial Operations"],
        userCount: countUsersByRole("Admin"),
        createdAt: new Date(),
      },
      {
        id: this.nextId.role++,
        name: "HR",
        permissions: ["User Management", "Dashboard Viewing", "Report Generation"],
        userCount: countUsersByRole("HR"),
        createdAt: new Date(),
      },
      {
        id: this.nextId.role++,
        name: "Manager",
        permissions: ["Team Management", "Dashboard Viewing", "Workflow Approval", "Report Generation"],
        userCount: countUsersByRole("Manager"),
        createdAt: new Date(),
      },
      {
        id: this.nextId.role++,
        name: "Business Analyst",
        permissions: ["Dashboard Viewing", "Report Generation", "Data Analysis", "Workflow Viewing"],
        userCount: countUsersByRole("Business Analyst"),
        createdAt: new Date(),
      },
      {
        id: this.nextId.role++,
        name: "Developer",
        permissions: ["Agent Management", "Workflow Creation", "API Access", "Tool Integration"],
        userCount: countUsersByRole("Developer"),
        createdAt: new Date(),
      },
      {
        id: this.nextId.role++,
        name: "Architect",
        permissions: ["Full Agent Management", "Workflow Creation", "System Design", "Integration Management"],
        userCount: countUsersByRole("Architect"),
        createdAt: new Date(),
      },
      {
        id: this.nextId.role++,
        name: "Engineer",
        permissions: ["Agent Management", "Workflow Creation", "Trace Viewing", "Debugging"],
        userCount: countUsersByRole("Engineer"),
        createdAt: new Date(),
      },
      {
        id: this.nextId.role++,
        name: "Viewer",
        permissions: ["Read-Only Access", "Dashboard Viewing"],
        userCount: countUsersByRole("Viewer"),
        createdAt: new Date(),
      },
    ];

    const defaultTraces: Trace[] = [
      {
        id: this.nextId.trace++,
        traceId: "trace-001",
        model: "gpt-4o-mini",
        status: "success",
        latency: 145,
        tokensInput: 1250,
        tokensOutput: 850,
        tokensTotal: 2100,
        cost: 42,
        timestamp: new Date(),
        sessionId: "session-001",
        agentId: 1,
      },
      {
        id: this.nextId.trace++,
        traceId: "trace-002",
        model: "claude-3-sonnet",
        status: "success",
        latency: 189,
        tokensInput: 980,
        tokensOutput: 1200,
        tokensTotal: 2180,
        cost: 65,
        timestamp: new Date(),
        sessionId: "session-001",
        agentId: 2,
      },
      {
        id: this.nextId.trace++,
        traceId: "trace-003",
        model: "gpt-4o-mini",
        status: "error",
        latency: 89,
        tokensInput: 450,
        tokensOutput: 0,
        tokensTotal: 450,
        cost: 9,
        timestamp: new Date(),
        sessionId: "session-002",
        agentId: 1,
      },
    ];

    const defaultWorkflows: Workflow[] = [
      {
        id: this.nextId.workflow++,
        name: "Customer Support Workflow",
        status: "active",
        description: "Automated customer support agent workflow",
        config: { nodes: [], edges: [] },
        lastEdited: new Date(),
        createdBy: "sarah.johnson@company.com",
        createdAt: new Date(),
      },
      {
        id: this.nextId.workflow++,
        name: "Data Processing Pipeline",
        status: "draft",
        description: "Data processing and transformation pipeline",
        config: { nodes: [], edges: [] },
        lastEdited: new Date(Date.now() - 86400000),
        createdBy: "michael.chen@company.com",
        createdAt: new Date(Date.now() - 86400000 * 2),
      },
      {
        id: this.nextId.workflow++,
        name: "Content Generation Flow",
        status: "active",
        description: "Content generation workflow",
        config: { nodes: [], edges: [] },
        lastEdited: new Date(Date.now() - 86400000 * 3),
        createdBy: "sarah.johnson@company.com",
        createdAt: new Date(Date.now() - 86400000 * 5),
      },
    ];

    const defaultFinancialRecords: FinancialRecord[] = [
      { id: this.nextId.financialRecord++, date: "Jan", spend: 4200, requests: 12000, model: null, agentId: null, createdAt: new Date() },
      { id: this.nextId.financialRecord++, date: "Feb", spend: 5100, requests: 15000, model: null, agentId: null, createdAt: new Date() },
      { id: this.nextId.financialRecord++, date: "Mar", spend: 4800, requests: 13500, model: null, agentId: null, createdAt: new Date() },
      { id: this.nextId.financialRecord++, date: "Apr", spend: 6200, requests: 18000, model: null, agentId: null, createdAt: new Date() },
      { id: this.nextId.financialRecord++, date: "May", spend: 7100, requests: 21000, model: null, agentId: null, createdAt: new Date() },
      { id: this.nextId.financialRecord++, date: "Jun", spend: 8400, requests: 24500, model: null, agentId: null, createdAt: new Date() },
    ];

    const defaultSecurityPolicies: SecurityPolicy[] = [
      {
        id: this.nextId.securityPolicy++,
        name: "Content Filtering",
        type: "content_filter",
        status: "enabled",
        description: "Filter inappropriate content and sensitive data",
        threshold: null,
        createdAt: new Date(),
        updatedAt: new Date(),
      },
      {
        id: this.nextId.securityPolicy++,
        name: "Cost Limits",
        type: "cost_limit",
        status: "enabled",
        description: "Monthly spending cap for AI operations",
        threshold: "$10,000/month",
        createdAt: new Date(),
        updatedAt: new Date(),
      },
      {
        id: this.nextId.securityPolicy++,
        name: "Rate Limiting",
        type: "rate_limit",
        status: "warning",
        description: "API request rate limiting",
        threshold: "1000 req/min",
        createdAt: new Date(),
        updatedAt: new Date(),
      },
    ];

    const defaultSecurityLogs: SecurityLog[] = [
      {
        id: this.nextId.securityLog++,
        eventType: "Policy Violation",
        severity: "high",
        message: "Content filter triggered on agent response",
        source: "Text Summarizer Agent",
        userId: "user-1",
        metadata: { agentId: 4, reason: "Sensitive content detected" },
        timestamp: new Date(Date.now() - 3600000),
      },
      {
        id: this.nextId.securityLog++,
        eventType: "Rate Limit Exceeded",
        severity: "medium",
        message: "API rate limit exceeded for user",
        source: "API Gateway",
        userId: "user-2",
        metadata: { requestCount: 1250, limit: 1000 },
        timestamp: new Date(Date.now() - 7200000),
      },
      {
        id: this.nextId.securityLog++,
        eventType: "Authentication Success",
        severity: "info",
        message: "User successfully authenticated",
        source: "Auth Service",
        userId: "user-3",
        metadata: { method: "OIDC" },
        timestamp: new Date(Date.now() - 10800000),
      },
    ];

    const defaultKnowledgeDocuments: KnowledgeDocument[] = [
      {
        id: this.nextId.knowledgeDocument++,
        title: "Platform Architecture Overview",
        content: "The MYC-X platform follows a multi-tiered architecture with Super Agents coordinating Sub Agents and Tool Agents. The system uses IBM Carbon design principles and provides comprehensive monitoring through FinOps and TechOps dashboards.",
        fileType: "text/plain",
        fileSize: 245,
        uploadedBy: "sarah.johnson@company.com",
        tags: ["architecture", "platform", "overview"],
        createdAt: new Date(Date.now() - 86400000 * 7),
      },
      {
        id: this.nextId.knowledgeDocument++,
        title: "Agent Onboarding Guide",
        content: "To onboard a new agent, navigate to the Catalog > Agents section and click 'Onboard Agent'. Provide the agent name, type (Super or Sub), version, environment, and description. Link it to parent agents if applicable.",
        fileType: "text/plain",
        fileSize: 189,
        uploadedBy: "michael.chen@company.com",
        tags: ["guide", "agents", "onboarding"],
        createdAt: new Date(Date.now() - 86400000 * 5),
      },
    ];

    defaultAgents.forEach(agent => this.agents.set(agent.id, agent));
    defaultTools.forEach(tool => this.tools.set(tool.id, tool));
    defaultUsers.forEach(user => this.users.set(user.id, user));
    defaultRoles.forEach(role => this.roles.set(role.id, role));
    defaultTraces.forEach(trace => this.traces.set(trace.id, trace));
    defaultWorkflows.forEach(workflow => this.workflows.set(workflow.id, workflow));
    defaultFinancialRecords.forEach(record => this.financialRecords.set(record.id, record));
    defaultSecurityPolicies.forEach(policy => this.securityPolicies.set(policy.id, policy));
    defaultSecurityLogs.forEach(log => this.securityLogs.set(log.id, log));
    defaultKnowledgeDocuments.forEach(doc => this.knowledgeDocuments.set(doc.id, doc));

    // Seed agent health status data
    defaultAgents.forEach(agent => {
      const healthStatus = {
        id: this.nextId.agentHealthStatus++,
        agentId: agent.id,
        status: agent.status === 'active' || agent.status === 'success' ? 'healthy' : 'degraded',
        uptime: Math.floor(Math.random() * 86400) + 3600,
        lastHeartbeat: new Date(),
        errorCount: agent.status === 'active' ? Math.floor(Math.random() * 3) : Math.floor(Math.random() * 10),
        avgResponseTime: Math.floor(Math.random() * 500) + 100,
        successRate: agent.status === 'active' ? 95 + Math.floor(Math.random() * 5) : 80 + Math.floor(Math.random() * 15),
        metadata: null,
        updatedAt: new Date(),
      };
      this.agentHealthStatus.set(healthStatus.id, healthStatus);
    });

    // Seed business KPIs data
    const today = new Date().toISOString().split('T')[0];
    const kpiData = [
      {
        id: this.nextId.businessKpi++,
        date: today,
        metricName: 'hours_saved',
        metricValue: 150,
        targetValue: 200,
        agentId: null,
        category: 'productivity',
        description: 'Total hours saved by AI agents this month',
        createdAt: new Date(),
      },
      {
        id: this.nextId.businessKpi++,
        date: today,
        metricName: 'customer_satisfaction',
        metricValue: 92,
        targetValue: 95,
        agentId: null,
        category: 'satisfaction',
        description: 'Customer satisfaction score (0-100)',
        createdAt: new Date(),
      },
      {
        id: this.nextId.businessKpi++,
        date: today,
        metricName: 'tasks_automated',
        metricValue: 450,
        targetValue: 500,
        agentId: null,
        category: 'efficiency',
        description: 'Number of tasks automated',
        createdAt: new Date(),
      },
    ];
    kpiData.forEach(kpi => this.businessKpis.set(kpi.id, kpi));
  }

  private ensureSuperUser() {
    const hasActiveSuperUserL1 = Array.from(this.users.values()).some(
      user => user.role === "Super User Level 1" && user.status === "active"
    );
    
    if (!hasActiveSuperUserL1) {
      // Create the primary super admin account for the creator
      const superUser: User = {
        id: "super-user-admin-001",
        email: "surya.pratapsingh@photon.com",
        firstName: "Surya",
        lastName: "Pratap Singh",
        profileImageUrl: null,
        role: "Super User Level 1",
        status: "active",
        approvedBy: "system",
        approvedAt: new Date(),
        createdAt: new Date(),
        updatedAt: new Date(),
      };
      this.users.set(superUser.id, superUser);
      console.log("✓ Initialized Super User Level 1:", superUser.email);
    }
  }

  async getAgents(): Promise<Agent[]> {
    return Array.from(this.agents.values());
  }

  async getAgent(id: number): Promise<Agent | undefined> {
    return this.agents.get(id);
  }

  async createAgent(insertAgent: InsertAgent): Promise<Agent> {
    const agent: Agent = {
      ...insertAgent,
      id: this.nextId.agent++,
      domain: insertAgent.domain || null,
      linkedTo: insertAgent.linkedTo || [],
      endpoint: insertAgent.endpoint || null,
      description: insertAgent.description || null,
      createdAt: new Date(),
    };
    this.agents.set(agent.id, agent);
    return agent;
  }

  async updateAgent(id: number, updates: Partial<InsertAgent>): Promise<Agent | undefined> {
    const agent = this.agents.get(id);
    if (!agent) return undefined;
    const updated = { ...agent, ...updates };
    this.agents.set(id, updated);
    return updated;
  }

  async deleteAgent(id: number): Promise<boolean> {
    return this.agents.delete(id);
  }

  async getTools(): Promise<Tool[]> {
    return Array.from(this.tools.values());
  }

  async getTool(id: number): Promise<Tool | undefined> {
    return this.tools.get(id);
  }

  async createTool(insertTool: InsertTool): Promise<Tool> {
    const tool: Tool = {
      ...insertTool,
      id: this.nextId.tool++,
      description: insertTool.description || null,
      createdAt: new Date(),
    };
    this.tools.set(tool.id, tool);
    return tool;
  }

  async updateTool(id: number, updates: Partial<InsertTool>): Promise<Tool | undefined> {
    const tool = this.tools.get(id);
    if (!tool) return undefined;
    const updated = { ...tool, ...updates };
    this.tools.set(id, updated);
    return updated;
  }

  async deleteTool(id: number): Promise<boolean> {
    return this.tools.delete(id);
  }

  async getUsers(): Promise<User[]> {
    return Array.from(this.users.values());
  }

  async getUser(id: string): Promise<User | undefined> {
    return this.users.get(id);
  }

  async getUserByEmail(email: string): Promise<User | undefined> {
    return Array.from(this.users.values()).find(user => user.email === email);
  }

  async upsertUser(userData: UpsertUser): Promise<User> {
    const existingUser = userData.id ? this.users.get(userData.id) : undefined;
    
    // Auto-approve and promote super admin emails (creator + system admin)
    const SUPER_ADMIN_EMAILS = [
      "admin@mycx.ai",
      "suryapratap.singh46@live.com",
      "surya.pratapsingh@photon.com",
      "xdcx4457@leeds.ac.uk",
      "suryapratap.singh461@gmail.com"
    ];
    const isSuperAdmin = userData.email ? SUPER_ADMIN_EMAILS.includes(userData.email) : false;
    const defaultRole = isSuperAdmin ? "Super User Level 1" : (userData.role || "Viewer");
    const defaultStatus = isSuperAdmin ? "active" : (userData.status || "pending");
    
    const user: User = {
      id: userData.id || `user-${Date.now()}`,
      email: userData.email || null,
      firstName: userData.firstName || null,
      lastName: userData.lastName || null,
      profileImageUrl: userData.profileImageUrl || null,
      role: existingUser?.role || defaultRole,
      status: existingUser?.status || defaultStatus,
      approvedBy: isSuperAdmin ? "system" : (userData.approvedBy || null),
      approvedAt: isSuperAdmin ? new Date() : (userData.approvedAt || null),
      createdAt: existingUser?.createdAt || new Date(),
      updatedAt: new Date(),
    };
    this.users.set(user.id, user);
    return user;
  }

  async updateUser(id: string, updates: Partial<UpsertUser>): Promise<User | undefined> {
    const user = this.users.get(id);
    if (!user) return undefined;
    const updated = { ...user, ...updates, updatedAt: new Date() };
    this.users.set(id, updated);
    return updated;
  }

  async deleteUser(id: string): Promise<boolean> {
    return this.users.delete(id);
  }

  async approveUser(userId: string, approvedBy: string): Promise<User | undefined> {
    const user = this.users.get(userId);
    if (!user) return undefined;
    
    const updated: User = {
      ...user,
      status: "active",
      approvedBy,
      approvedAt: new Date(),
      updatedAt: new Date(),
    };
    
    this.users.set(userId, updated);
    return updated;
  }

  async getPendingUsers(): Promise<User[]> {
    return Array.from(this.users.values()).filter(user => user.status === "pending");
  }

  async getRoles(): Promise<Role[]> {
    return Array.from(this.roles.values());
  }

  async getRole(id: number): Promise<Role | undefined> {
    return this.roles.get(id);
  }

  async createRole(insertRole: InsertRole): Promise<Role> {
    const role: Role = {
      ...insertRole,
      id: this.nextId.role++,
      userCount: insertRole.userCount || 0,
      createdAt: new Date(),
    };
    this.roles.set(role.id, role);
    return role;
  }

  async updateRole(id: number, updates: Partial<InsertRole>): Promise<Role | undefined> {
    const role = this.roles.get(id);
    if (!role) return undefined;
    const updated = { ...role, ...updates };
    this.roles.set(id, updated);
    return updated;
  }

  async deleteRole(id: number): Promise<boolean> {
    return this.roles.delete(id);
  }

  async getTraces(filters?: { model?: string; status?: string }): Promise<Trace[]> {
    let traces = Array.from(this.traces.values());
    
    if (filters?.model) {
      traces = traces.filter(trace => trace.model === filters.model);
    }
    
    if (filters?.status) {
      traces = traces.filter(trace => trace.status === filters.status);
    }
    
    return traces.sort((a, b) => b.timestamp.getTime() - a.timestamp.getTime());
  }

  async getTrace(id: number): Promise<Trace | undefined> {
    return this.traces.get(id);
  }

  async createTrace(insertTrace: InsertTrace): Promise<Trace> {
    const trace: Trace = {
      ...insertTrace,
      id: this.nextId.trace++,
      sessionId: insertTrace.sessionId || null,
      agentId: insertTrace.agentId || null,
      timestamp: new Date(),
    };
    this.traces.set(trace.id, trace);
    return trace;
  }

  async getWorkflows(): Promise<Workflow[]> {
    return Array.from(this.workflows.values())
      .sort((a, b) => b.lastEdited.getTime() - a.lastEdited.getTime());
  }

  async getWorkflow(id: number): Promise<Workflow | undefined> {
    return this.workflows.get(id);
  }

  async createWorkflow(insertWorkflow: InsertWorkflow): Promise<Workflow> {
    const workflow: Workflow = {
      ...insertWorkflow,
      id: this.nextId.workflow++,
      description: insertWorkflow.description || null,
      config: insertWorkflow.config || null,
      lastEdited: new Date(),
      createdAt: new Date(),
    };
    this.workflows.set(workflow.id, workflow);
    return workflow;
  }

  async updateWorkflow(id: number, updates: Partial<InsertWorkflow>): Promise<Workflow | undefined> {
    const workflow = this.workflows.get(id);
    if (!workflow) return undefined;
    const updated = { ...workflow, ...updates, lastEdited: new Date() };
    this.workflows.set(id, updated);
    return updated;
  }

  async deleteWorkflow(id: number): Promise<boolean> {
    return this.workflows.delete(id);
  }

  async getFinancialRecords(dateRange?: { start: string; end: string }): Promise<FinancialRecord[]> {
    let records = Array.from(this.financialRecords.values());
    
    if (dateRange) {
      records = records.filter(record => 
        record.date >= dateRange.start && record.date <= dateRange.end
      );
    }
    
    return records;
  }

  async createFinancialRecord(insertRecord: InsertFinancialRecord): Promise<FinancialRecord> {
    const record: FinancialRecord = {
      ...insertRecord,
      id: this.nextId.financialRecord++,
      model: insertRecord.model || null,
      agentId: insertRecord.agentId || null,
      createdAt: new Date(),
    };
    this.financialRecords.set(record.id, record);
    return record;
  }

  async getSecurityPolicies(): Promise<SecurityPolicy[]> {
    return Array.from(this.securityPolicies.values());
  }

  async createSecurityPolicy(insertPolicy: InsertSecurityPolicy): Promise<SecurityPolicy> {
    const policy: SecurityPolicy = {
      ...insertPolicy,
      id: this.nextId.securityPolicy++,
      description: insertPolicy.description || null,
      threshold: insertPolicy.threshold || null,
      createdAt: new Date(),
      updatedAt: new Date(),
    };
    this.securityPolicies.set(policy.id, policy);
    return policy;
  }

  async updateSecurityPolicy(id: number, updates: Partial<InsertSecurityPolicy>): Promise<SecurityPolicy | undefined> {
    const policy = this.securityPolicies.get(id);
    if (!policy) return undefined;
    const updated = { ...policy, ...updates, updatedAt: new Date() };
    this.securityPolicies.set(id, updated);
    return updated;
  }

  async deleteSecurityPolicy(id: number): Promise<boolean> {
    return this.securityPolicies.delete(id);
  }

  async getSecurityLogs(filters?: { severity?: string; eventType?: string }): Promise<SecurityLog[]> {
    let logs = Array.from(this.securityLogs.values());
    
    if (filters?.severity) {
      logs = logs.filter(log => log.severity === filters.severity);
    }
    
    if (filters?.eventType) {
      logs = logs.filter(log => log.eventType === filters.eventType);
    }
    
    return logs.sort((a, b) => b.timestamp.getTime() - a.timestamp.getTime());
  }

  async createSecurityLog(insertLog: InsertSecurityLog): Promise<SecurityLog> {
    const log: SecurityLog = {
      ...insertLog,
      id: this.nextId.securityLog++,
      source: insertLog.source || null,
      userId: insertLog.userId || null,
      metadata: insertLog.metadata || null,
      timestamp: new Date(),
    };
    this.securityLogs.set(log.id, log);
    return log;
  }

  async getKnowledgeDocuments(search?: string): Promise<KnowledgeDocument[]> {
    let docs = Array.from(this.knowledgeDocuments.values());
    
    if (search) {
      const searchLower = search.toLowerCase();
      docs = docs.filter(doc => 
        doc.title.toLowerCase().includes(searchLower) ||
        doc.content.toLowerCase().includes(searchLower) ||
        doc.tags.some(tag => tag.toLowerCase().includes(searchLower))
      );
    }
    
    return docs.sort((a, b) => b.createdAt.getTime() - a.createdAt.getTime());
  }

  async createKnowledgeDocument(insertDoc: InsertKnowledgeDocument): Promise<KnowledgeDocument> {
    const doc: KnowledgeDocument = {
      id: this.nextId.knowledgeDocument++,
      title: insertDoc.title,
      content: insertDoc.content,
      fileType: insertDoc.fileType,
      fileSize: insertDoc.fileSize,
      uploadedBy: insertDoc.uploadedBy,
      tags: insertDoc.tags || [],
      createdAt: new Date(),
    };
    this.knowledgeDocuments.set(doc.id, doc);
    return doc;
  }

  async deleteKnowledgeDocument(id: number): Promise<boolean> {
    return this.knowledgeDocuments.delete(id);
  }

  async getAuditLogs(filters?: { userId?: string; action?: string; resource?: string }): Promise<AuditLog[]> {
    let logs = Array.from(this.auditLogs.values());
    if (filters?.userId) {
      logs = logs.filter(log => log.userId === filters.userId);
    }
    if (filters?.action) {
      logs = logs.filter(log => log.action === filters.action);
    }
    if (filters?.resource) {
      logs = logs.filter(log => log.resource === filters.resource);
    }
    return logs.sort((a, b) => b.timestamp.getTime() - a.timestamp.getTime());
  }

  async createAuditLog(log: InsertAuditLog): Promise<AuditLog> {
    const id = this.nextId.auditLog++;
    const newLog: AuditLog = {
      id,
      userId: log.userId,
      userName: log.userName || null,
      action: log.action,
      resource: log.resource,
      resourceId: log.resourceId || null,
      details: log.details || null,
      ipAddress: log.ipAddress || null,
      userAgent: log.userAgent || null,
      status: log.status || 'success',
      timestamp: new Date(),
    };
    this.auditLogs.set(id, newLog);
    return newLog;
  }

  async getAgentHealthStatus(agentId?: number): Promise<AgentHealthStatus[]> {
    let statuses = Array.from(this.agentHealthStatus.values());
    if (agentId) {
      statuses = statuses.filter(status => status.agentId === agentId);
    }
    return statuses;
  }

  async updateAgentHealthStatus(agentId: number, statusUpdate: Partial<InsertAgentHealthStatus>): Promise<AgentHealthStatus | undefined> {
    const existing = Array.from(this.agentHealthStatus.values()).find(s => s.agentId === agentId);
    if (existing) {
      const updated: AgentHealthStatus = {
        ...existing,
        ...statusUpdate,
        agentId,
        updatedAt: new Date(),
      };
      this.agentHealthStatus.set(existing.id, updated);
      return updated;
    }
    const id = this.nextId.agentHealthStatus++;
    const newStatus: AgentHealthStatus = {
      id,
      agentId,
      status: statusUpdate.status || 'healthy',
      uptime: statusUpdate.uptime || 0,
      lastHeartbeat: statusUpdate.lastHeartbeat || new Date(),
      errorCount: statusUpdate.errorCount || 0,
      avgResponseTime: statusUpdate.avgResponseTime || 0,
      successRate: statusUpdate.successRate || 100,
      metadata: statusUpdate.metadata || null,
      updatedAt: new Date(),
    };
    this.agentHealthStatus.set(id, newStatus);
    return newStatus;
  }

  async getBusinessKpis(filters?: { category?: string; date?: string }): Promise<BusinessKpi[]> {
    let kpis = Array.from(this.businessKpis.values());
    if (filters?.category) {
      kpis = kpis.filter(kpi => kpi.category === filters.category);
    }
    if (filters?.date) {
      kpis = kpis.filter(kpi => kpi.date === filters.date);
    }
    return kpis.sort((a, b) => b.createdAt.getTime() - a.createdAt.getTime());
  }

  async createBusinessKpi(kpi: InsertBusinessKpi): Promise<BusinessKpi> {
    const id = this.nextId.businessKpi++;
    const newKpi: BusinessKpi = {
      id,
      date: kpi.date,
      metricName: kpi.metricName,
      metricValue: kpi.metricValue,
      targetValue: kpi.targetValue || null,
      agentId: kpi.agentId || null,
      category: kpi.category,
      description: kpi.description || null,
      createdAt: new Date(),
    };
    this.businessKpis.set(id, newKpi);
    return newKpi;
  }

  async getComplianceReports(type?: string): Promise<ComplianceReport[]> {
    let reports = Array.from(this.complianceReports.values());
    if (type) {
      reports = reports.filter(report => report.reportType === type);
    }
    return reports.sort((a, b) => b.createdAt.getTime() - a.createdAt.getTime());
  }

  async createComplianceReport(report: InsertComplianceReport): Promise<ComplianceReport> {
    const id = this.nextId.complianceReport++;
    const newReport: ComplianceReport = {
      id,
      ...report,
      findings: report.findings || null,
      recommendations: report.recommendations || null,
      createdAt: new Date(),
    };
    this.complianceReports.set(id, newReport);
    return newReport;
  }
}

export const storage = new MemStorage();
