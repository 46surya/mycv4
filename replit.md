# MYC-X - Enterprise AI Agent Operating System

## 🏗️ Microservices Architecture

### Current State
**✅ MYC-X Core Platform - RUNNING**
- Full-stack TypeScript application (React + Express + PostgreSQL)
- Port: 5000 (frontend + backend unified)
- Status: Production ready with basic RBAC, agent orchestration, FinOps/TechOps dashboards

**📦 Additional Services - Integration Ready**
The platform is designed to work with two additional microservices:

### Service 1: pmiddleware (Python FastAPI Backend)
**Repository**: https://github.com/46surya/pmiddleware

**Capabilities**:
- Advanced 8-level hierarchical RBAC system
  - Platform → Tenant Group → Tenant → Domain → Team → User → Project → AI Agent
- Multi-tenant architecture with 19+ PostgreSQL tables
- 13 roles with 61 granular permissions across 4 categories
- Full observability stack (OpenTelemetry, Prometheus, Jaeger)
- LangFlow integration for visual workflow building
- Ontological intelligence engine
- Agent catalog management
- 16 pre-populated users with complete org structure

**Tech Stack**:
- Python 3.11
- FastAPI + Uvicorn
- SQLAlchemy + PostgreSQL
- JWT authentication
- Redis for caching
- Azure integration (Key Vault, Storage, Monitor)

**If Running Locally**:
```bash
# In separate terminal or environment:
cd /path/to/pmiddleware
pip install -r requirements.txt
python main.py  # Runs on port 8000
```

**Environment Variables**:
```bash
PMIDDLEWARE_ENABLED=true
PMIDDLEWARE_URL=http://localhost:8000
```

### Service 2: pagents (Python AI Agents)
**Repository**: https://github.com/46surya/pagents

**Capabilities**:
- Super Flow Agent for advanced AI orchestration
- Google Cloud / Vertex AI integration
- OpenAI and Anthropic AI model support
- MCP (Model Context Protocol) toolset
- Agent tree hierarchies
- Multi-model agent orchestration
- Real-time tracing and monitoring

**Tech Stack**:
- Python 3.11
- FastAPI + Uvicorn
- Google Cloud AI Platform
- OpenAI API
- LangChain for agent workflows

**If Running Locally**:
```bash
# In separate terminal or environment:
cd /path/to/pagents
pip install -r requirements.txt
python server.py  # Runs on port 8001
```

**Environment Variables**:
```bash
PAGENTS_ENABLED=true
PAGENTS_URL=http://localhost:8001
```

### Service 3: pui (React UI Library)
**Repository**: https://github.com/46surya/pui

**Available Components & Features**:
- **Monaco Code Editor** - Professional code editing experience
  - Syntax highlighting for multiple languages
  - IntelliSense and autocomplete
  - Theme customization support
  - Integration: `@monaco-editor/react`, `monaco-themes`

- **Real-time Collaboration** - Live updates across users
  - Socket.io client integration
  - Real-time state synchronization
  - Multi-user collaboration features

- **Voice Features** - Speech recognition capabilities
  - React Speech Recognition integration
  - Voice-to-text functionality
  - Voice command support

- **Additional UI Components**:
  - Bootstrap 5 integration with `bootstrap-icons`
  - React Router DOM for routing
  - React Code Blocks for displaying code snippets
  - Lucide React icons (already integrated in MYC-X)

**Integration Status**: 
- MYC-X already has comprehensive UI with Shadcn components
- pui features can be selectively added when needed:
  - **Monaco Editor** - Could enhance Studio page with code editing
  - **Socket.io** - Could enable real-time multi-user collaboration
  - **Speech Recognition** - Could add voice commands to "Let's Do It" page

**Note**: Most core UI functionality is already covered by MYC-X's Shadcn UI + Tailwind stack. Integrate pui features only for specific advanced capabilities.

---

## 🔌 API Gateway Integration

The MYC-X server includes an API gateway (`server/api-gateway.ts`) that routes requests to microservices:

### Routing Strategy

**MYC-X Native Routes** (Port 5000):
- `/api/agents` - Basic agent CRUD (MYC-X native)
- `/api/tools` - Tool management
- `/api/workflows` - Workflow orchestration
- `/api/orchestrate` - Natural language agent creation
- `/api/auth/user` - User authentication
- `/api/finops/*` - Financial operations dashboard
- `/api/techops/*` - Technical operations dashboard

**Proxied to pmiddleware** (Port 8000 → `/api/middleware/*`):
- `/api/middleware/v1/tenant-groups` - Tenant group management
- `/api/middleware/v1/tenants` - Tenant management
- `/api/middleware/v1/domains` - Domain hierarchy
- `/api/middleware/v1/teams` - Team management
- `/api/middleware/v1/auth/login` - Advanced JWT authentication
- `/api/middleware/v1/roles` - Role CRUD with 61 permissions
- `/api/middleware/v1/users` - User management with multi-tenant context
- `/api/middleware/v1/agent-catalog` - Comprehensive agent catalog
- `/api/middleware/v1/langflow/*` - LangFlow visual workflows

**Proxied to pagents** (Port 8001 → `/api/agents-service/*`):
- `/api/agents-service/super-flow` - Super Flow Agent orchestration
- `/api/agents-service/agent-tree` - Agent hierarchy execution
- `/api/agents-service/mcp/*` - Model Context Protocol tools

**Service Status**:
- `/api/services/status` - Health check for all microservices

---

## 🚀 Deployment Options

### Option 1: MYC-X Only (Current Setup)
Run just the MYC-X platform for basic AI agent orchestration:
```bash
npm run dev  # Development (port 5000)
npm run build && npm start  # Production
```

### Option 2: Full Microservices (Recommended for Enterprise)
Run all three services for complete functionality:

**Terminal 1 - MYC-X Frontend & API Gateway**:
```bash
npm run dev  # Port 5000
```

**Terminal 2 - pmiddleware (Advanced RBAC)**:
```bash
cd /path/to/pmiddleware
python main.py  # Port 8000
```

**Terminal 3 - pagents (AI Agent Service)**:
```bash
cd /path/to/pagents
python server.py  # Port 8001
```

### Option 3: Container Orchestration (Production)
Use Docker Compose or Kubernetes to orchestrate all services:
```yaml
# docker-compose.yml example
services:
  mycx:
    build: .
    ports: ["5000:5000"]
    environment:
      PMIDDLEWARE_ENABLED: "true"
      PMIDDLEWARE_URL: "http://pmiddleware:8000"
      PAGENTS_ENABLED: "true"
      PAGENTS_URL: "http://pagents:8001"
  
  pmiddleware:
    image: pmiddleware:latest
    ports: ["8000:8000"]
  
  pagents:
    image: pagents:latest
    ports: ["8001:8001"]
```

---

## 🗄️ Database Architecture

### MYC-X Native Tables (10)
- `agents` - AI agents catalog (Super Agents & Sub Agents)
- `tools` - External tools and APIs
- `users` - User profiles with Replit Auth
- `sessions` - Session management
- `roles` - Basic role definitions
- `traces` - LLM API call traces for monitoring
- `workflows` - Visual workflow configurations
- `financial_records` - Cost tracking and FinOps
- `security_policies` - Security guardrails
- `security_logs` - Security audit trail
- `knowledge_documents` - Knowledge base documents

### pmiddleware Tables (19+)
When pmiddleware is enabled, it uses the same PostgreSQL database with additional tables:
- `phtnai_tenant_group` - Top-level tenant groups
- `phtnai_tenant` - Tenant organizations
- `phtnai_domain` - Business domains (Product, Engineering, Sales, Finance)
- `phtnai_team` - Teams within domains
- `phtnai_users` - Extended user profiles with multi-tenant context
- `phtnai_roles` - 13 predefined roles
- `phtnai_permissions` - 61 granular permissions
- `phtnai_roles_permissions` - Role-permission mappings
- `phtnai_users_roles` - User-role assignments (multi-role support)
- `phtnai_ai_agent_catalog` - Comprehensive agent templates
- `phtnai_ai_model_catalog` - AI model registry
- `phtnai_ai_tool_catalog` - Extended tool catalog
- ... and more for ontology, projects, specifications

**Database Compatibility**: Both systems can coexist using the same PostgreSQL instance with different table prefixes.

---

## 🔐 Security & Secrets

### Required Environment Variables

**MYC-X Core**:
```bash
DATABASE_URL=postgresql://...
OPENAI_API_KEY=sk-...
REPL_ID=...
REPLIT_DOMAINS=...
SESSION_SECRET=...
```

**pmiddleware (if enabled)**:
```bash
PMIDDLEWARE_ENABLED=true
PMIDDLEWARE_URL=http://localhost:8000
DATABASE_URL=postgresql://...  # Same database
JWT_SECRET_KEY=...
REDIS_URL=redis://...
AZURE_KEY_VAULT_URL=...  # Optional
```

**pagents (if enabled)**:
```bash
PAGENTS_ENABLED=true
PAGENTS_URL=http://localhost:8001
GOOGLE_APPLICATION_CREDENTIALS=/path/to/key.json
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=...
```

---

## 🎯 Feature Matrix

| Feature | MYC-X Native | + pmiddleware | + pagents |
|---------|-------------|---------------|-----------|
| **RBAC** | Basic (8 roles) | ✅ Advanced (13 roles, 61 permissions) | - |
| **Multi-tenancy** | Single tenant | ✅ 8-level hierarchy | - |
| **Agent Orchestration** | ✅ Natural language | ✅ Catalog-based | ✅ Advanced workflows |
| **Visual Workflows** | ✅ ReactFlow | ✅ LangFlow integration | - |
| **FinOps Dashboard** | ✅ Basic metrics | ✅ Advanced analytics | - |
| **TechOps Dashboard** | ✅ Basic metrics | ✅ Full observability | ✅ Agent tracing |
| **Knowledge Base** | ✅ Document upload | - | - |
| **Security Guardrails** | ✅ Policies & logs | ✅ Enhanced policies | - |
| **AI Models** | OpenAI GPT-4/GPT-4o | OpenAI | ✅ Multi-model (OpenAI, Vertex AI, Anthropic) |
| **Agent Types** | Super & Sub Agents | ✅ Catalog templates | ✅ Super Flow Agent |

---

## 📚 User Guides

### For Basic Users (MYC-X Only)
1. Login with Replit Auth
2. First user becomes "Super User Level 1" automatically
3. Use "Let's Do It" page to create agents with natural language
4. View FinOps and TechOps dashboards for metrics

### For Enterprise (Full Microservices)
1. Setup all three services following deployment guide
2. Configure environment variables for service discovery
3. Use pmiddleware for advanced RBAC and tenant management
4. Leverage pagents for complex AI agent workflows
5. MYC-X UI serves as unified frontend for all services

---

## 🔧 Development

### Tech Stack Summary
- **Frontend**: React 18, TypeScript, Wouter, TanStack Query, Shadcn UI, Tailwind CSS
- **Backend (MYC-X)**: Node.js, Express, Drizzle ORM, PostgreSQL
- **Backend (pmiddleware)**: Python 3.11, FastAPI, SQLAlchemy, PostgreSQL
- **Backend (pagents)**: Python 3.11, FastAPI, LangChain, Google Cloud AI
- **Database**: PostgreSQL (Neon on Replit)
- **Auth**: Replit Auth (OIDC) + JWT (pmiddleware)
- **AI**: OpenAI GPT-4/GPT-4o, Vertex AI, Anthropic Claude

### Adding New Features
1. **MYC-X Native**: Add to `server/routes.ts` and corresponding React pages
2. **pmiddleware Integration**: Add proxy routes in `server/api-gateway.ts`
3. **pagents Integration**: Extend API gateway for new agent types
4. **UI Components**: Check pui repo for reusable components

---

## 📈 Metrics & Monitoring

### MYC-X Built-in
- Cost tracking per request/model
- Token usage analytics
- Agent performance metrics
- Workflow execution stats

### pmiddleware (if enabled)
- OpenTelemetry tracing
- Prometheus metrics
- Jaeger distributed tracing
- Azure Monitor integration

### pagents (if enabled)
- Agent execution tracing
- Multi-model performance comparison
- Google Cloud logging

---

## 🚨 Troubleshooting

### MYC-X won't start
- Check DATABASE_URL is set
- Verify OPENAI_API_KEY is valid
- Ensure port 5000 is available

### pmiddleware connection failed
- Verify PMIDDLEWARE_ENABLED=true
- Check pmiddleware is running on port 8000
- Test health endpoint: `curl http://localhost:8000/health`

### pagents not responding
- Verify PAGENTS_ENABLED=true
- Check Google Cloud credentials are set
- Test health endpoint: `curl http://localhost:8001/health`

---

## 📝 Notes

- **Current Mode**: MYC-X standalone (microservices integration ready but disabled)
- **Database**: Shared PostgreSQL instance with separate table prefixes
- **Auth**: Replit Auth for MYC-X, JWT for pmiddleware
- **First User**: Auto-promoted to "Super User Level 1" with full permissions
- **API Documentation**: Swagger UI available at each service's `/docs` endpoint

---

**Version**: 3.0.0-microservices  
**Last Updated**: October 30, 2025  
**Architecture**: Microservices-ready, currently running MYC-X standalone  
**Status**: ✅ Production Ready (MYC-X), 📦 Integration Ready (pmiddleware, pagents)
