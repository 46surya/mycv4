# PHTN AI Middleware - Complete Low-Level Architecture

## Exhaustive System Architecture Diagram

```mermaid
graph TB
    subgraph "External Clients"
        CLIENT[Web Clients / Mobile Apps]
        LANGFLOW_EXT[LangFlow Instance]
        MONITORING_SYS[Monitoring Systems<br/>Prometheus/Grafana]
        SSO_PROVIDERS[SSO Providers<br/>Okta/Azure AD/Google/SAML]
    end

    subgraph "Load Balancer Layer"
        LB[Nginx/Azure Load Balancer<br/>Port 443 HTTPS]
    end

    subgraph "FastAPI Application - main.py"
        subgraph "Application Lifecycle - Lifespan Manager"
            STARTUP[Startup Handler]
            SHUTDOWN[Shutdown Handler]
            APP_STATE[Application State<br/>app.state]
        end

        subgraph "Middleware Stack - Request Pipeline"
            MW_CORS[CORSMiddleware<br/>Cross-Origin Resource Sharing]
            MW_TRUST[TrustedHostMiddleware<br/>Host Validation]
            MW_GZIP[GZipMiddleware<br/>Response Compression]
            MW_SEC[SecurityMiddleware<br/>Security Headers]
            MW_METRICS[MetricsMiddleware<br/>Prometheus Metrics]
            MW_CORE[CoreMiddleware<br/>Request/Response Logging]
            MW_AUTH[AuthMiddleware<br/>JWT Validation]
            MW_RATE[RateLimitMiddleware<br/>Rate Limiting]
            MW_REQ_ID[Request Correlation<br/>X-Request-ID, X-Correlation-ID]
        end

        subgraph "Configuration Layer - core/config.py"
            SETTINGS[Settings Manager<br/>Pydantic BaseSettings]
            
            subgraph "Configuration Modules"
                CFG_APP[App Settings<br/>name, version, debug]
                CFG_SERVER[Server Settings<br/>host:0.0.0.0, port:5000]
                CFG_DB[Database Settings<br/>pool_size, timeout]
                CFG_REDIS[Redis Settings<br/>url, clustering]
                CFG_SEC[Security Settings<br/>JWT, CORS, rate limits]
                CFG_MON[Monitoring Settings<br/>OTEL, Prometheus]
                CFG_WORKER[Worker Settings<br/>concurrency, queue]
                CFG_VAULT[Azure KeyVault Settings<br/>vault_url, enabled]
            end
            
            CONFIG_MGR[ConfigManager<br/>Secret Management]
            VAULT_CLIENT[AzureKeyVaultClient<br/>DefaultAzureCredential]
        end

        subgraph "Telemetry & Observability - utils/telemetry"
            LOGGER[Structlog Logger<br/>JSON Formatted]
            OTEL_TRACER[OpenTelemetry Tracer<br/>Distributed Tracing]
            OTEL_METER[OpenTelemetry Meter<br/>Custom Metrics]
            CTX_VARS[Context Variables<br/>request_id, correlation_id, user_id]
        end

        subgraph "Health & Metrics"
            HEALTH_CHK[HealthChecker<br/>core/health.py]
            
            subgraph "Health Check Types"
                HEALTH_DB[Database Health<br/>Connection + Query]
                HEALTH_REDIS[Redis Health<br/>Ping]
                HEALTH_SYS[System Health<br/>CPU, Memory, Disk]
            end
            
            PROM_METRICS[Prometheus Metrics]
            
            subgraph "Metric Types"
                METRIC_REQ_COUNT[request_count<br/>Counter by endpoint]
                METRIC_REQ_DUR[request_duration<br/>Histogram]
                METRIC_ACTIVE[active_requests<br/>Gauge]
                METRIC_REQ_SIZE[request_size<br/>Histogram]
                METRIC_RES_SIZE[response_size<br/>Histogram]
            end
        end
    end

    subgraph "Database Layer - PostgreSQL"
        subgraph "Connection Pool - asyncpg"
            DB_POOL[Connection Pool<br/>min:5, max:20, timeout:30s]
            DB_CONN[Database Connections<br/>Async Connections]
        end
        
        DB[(PostgreSQL 16.9<br/>Neon Database)]
        
        subgraph "Database Tables - 19+ Tables"
            subgraph "Authentication & RBAC"
                TBL_USERS[phtnai_users<br/>User accounts + credentials]
                TBL_ROLES[phtnai_roles<br/>Role definitions]
                TBL_PERMS[phtnai_permissions<br/>61 permissions]
                TBL_USER_ROLES[phtnai_users_roles<br/>User-role assignments]
                TBL_ROLE_PERMS[phtnai_roles_permissions<br/>Role-permission mappings]
                TBL_GROUPS[phtnai_groups<br/>User groups]
                TBL_GROUP_USERS[phtnai_groups_users<br/>Group memberships]
                TBL_GROUP_ROLES[phtnai_groups_roles<br/>Group roles]
                TBL_LOGIN_ATT[phtnai_login_attempts<br/>Audit log]
                TBL_SESSIONS[phtnai_user_sessions<br/>Active sessions]
            end
            
            subgraph "Tenant Hierarchy - 8 Levels"
                TBL_PLATFORM[phtnai_platform<br/>Platform root]
                TBL_TG[phtnai_tenant_group<br/>Organizations]
                TBL_TENANT[phtnai_tenant<br/>Business divisions]
                TBL_DOMAIN[phtnai_domain<br/>Departments]
                TBL_TEAM[phtnai_team<br/>Working units]
                TBL_PROJECT[phtnai_project<br/>Projects]
                TBL_AGENT[phtnai_agent_specification<br/>AI Agents]
            end
            
            subgraph "Catalogs"
                TBL_AGENT_CAT[phtnai_agent_catalog<br/>Agent templates]
                TBL_TOOL_CAT[phtnai_tool_catalog<br/>Tool definitions]
                TBL_MODEL_CAT[phtnai_model_catalog<br/>Model configs]
            end
        end
    end

    subgraph "API Layer - FastAPI Routers"
        subgraph "Core API Routes - /api/v1"
            ROUTER_REST[REST Router<br/>api/routes.py]
            ROUTER_SSE[SSE Router<br/>Server-Sent Events]
            ROUTER_AI[AI Conversation<br/>Chat endpoints]
            ROUTER_CONFIG[Config Router<br/>System config]
        end

        subgraph "Authentication & RBAC - /api/v1/auth"
            AUTH_ROUTER[Auth Router<br/>api/features/auth/routes.py]
            
            subgraph "Auth Endpoints"
                EP_LOGIN[POST /user-login<br/>Email/Password auth]
                EP_EXT_AUTH[POST /external-auth<br/>SSO auth]
                EP_ME[GET /me<br/>Current user]
                EP_PERMS[GET /permissions<br/>User permissions]
                EP_VALIDATE[POST /validate<br/>Token validation]
            end
            
            AUTH_SERVICE[AuthenticationService<br/>Business logic]
            AUTH_REPO[AuthenticationRepository<br/>Data access]
            
            subgraph "Auth Components"
                JWT_UTILS[JWT Utils<br/>Token creation/validation]
                PWD_HASH[Password Hashing<br/>bcrypt cost:12]
                RATE_LIMIT[Rate Limiter<br/>5 per email, 10 per IP]
                ACCOUNT_LOCK[Account Lockout<br/>5 attempts, 15min]
            end
            
            AUTH_DEPS[Auth Dependencies<br/>get_current_user, require_permission]
        end

        subgraph "Tenant Management - Multi-Tenant Hierarchy"
            TM_ROUTER[Tenant Management Router<br/>api/features/tenant_management/main_routes.py]
            
            subgraph "Hierarchical Routes"
                ROUTE_TG[Tenant Group Routes<br/>/platform/tenant-groups]
                ROUTE_TENANT[Tenant Routes<br/>/organization/tenants]
                ROUTE_DOMAIN[Domain Routes<br/>/tenant/domains]
                ROUTE_TEAM[Team Routes<br/>/domain/teams]
                ROUTE_USER[User Routes<br/>/team/users]
                ROUTE_PROJECT[Project Routes<br/>/workspace/projects]
                ROUTE_AGENT[Agent Routes<br/>/workspace/agents]
            end
            
            TM_SERVICE[TenantManagementService<br/>Business orchestration]
            TM_REPO[TenantManagementRepository<br/>CRUD operations]
            
            subgraph "RBAC Enforcement"
                PERM_CHECK[Permission Checker<br/>require_permission decorator]
                ROLE_ASSIGN[Role Assignment<br/>Context-aware roles]
                PERM_HIER[Permission Hierarchy<br/>MANAGE > EDIT > VIEW]
            end
        end

        subgraph "Dashboard APIs"
            DASH_ROUTER[Dashboard Router<br/>General dashboards]
            
            subgraph "FinOps Dashboards"
                FINOPS_ROUTER[FinOps Router<br/>Usage tracking]
                FINOPS_DASH[FinOps Dashboard<br/>Cost analytics]
                OPENAI_PLUGIN[OpenAI Plugin<br/>Cost API integration]
            end
            
            subgraph "TechOps Dashboards"
                TECHOPS_ROUTER[TechOps Router<br/>Operational metrics]
                TECHOPS_OBS[TechOps Observability<br/>System monitoring]
            end
        end

        subgraph "Catalog APIs"
            CAT_AGENT[Agent Catalog Router<br/>Template management]
            CAT_TOOL[Tool Catalog Router<br/>Tool definitions]
            CAT_MODEL[Model Catalog Router<br/>Model configs]
            CAT_ONTO[Ontology Catalog Router<br/>Ontology management]
        end

        subgraph "LangFlow Integration - WebSocket Bridge"
            LANGFLOW_ROUTER[LangFlow Router<br/>/api/v1/langflow]
            
            subgraph "LangFlow REST API"
                EP_LF_REGISTER[POST /register-agent-workflow]
                EP_LF_STATUS[GET /bridge-status]
                EP_LF_AGENTS[GET /active-agents]
                EP_LF_WORKFLOWS[GET /workflows]
            end
            
            BRIDGE[LangFlowBridge<br/>bidirectional_bridge.py]
            
            subgraph "Bridge State Management"
                STATE_LF_CONN[langflow_connections<br/>Set[WebSocket]]
                STATE_PHTN_CONN[phtn_frontend_connections<br/>Set[WebSocket]]
                STATE_AGENT_WF[agent_workflows<br/>Dict[agent_id, workflow_id]]
                STATE_WF_AGENTS[workflow_agents<br/>Dict[workflow_id, Set[agent_ids]]]
                STATE_ACTIVE_EXEC[active_executions<br/>Dict[agent_id, state]]
                STATE_CONN_META[connection_metadata<br/>Dict[conn_id, metadata]]
            end
            
            WF_SYNC_MGR[WorkflowSyncManager<br/>workflow_sync.py]
            
            subgraph "Workflow Conversion"
                CONV_A2W[Agent → Workflow<br/>export_agent_to_workflow]
                CONV_W2A[Workflow → Agent<br/>import_workflow_to_agent]
                NODE_GEN[Node Generation<br/>create_nodes_from_agent_spec]
                EDGE_GEN[Edge Generation<br/>create_edges_from_nodes]
                CAP_EXTRACT[Capability Extraction<br/>from nodes]
                SKILL_EXTRACT[Skill Extraction<br/>from workflow]
                COMPLEX_ANALYZE[Complexity Analysis<br/>experience level]
            end
            
            LIVE_UPDATER[LiveUpdater<br/>live_updater.py]
            
            subgraph "Update Processing"
                UPD_QUEUE[Update Queue<br/>asyncio.Queue]
                UPD_PROCESSOR[Update Processor<br/>Background task]
                UPD_AGENT_PARAM[sync_agent_parameters]
                UPD_WF_NODE[sync_workflow_node]
                UPD_RT_EXEC[handle_real_time_execution]
                UPD_BATCH[handle_batch_update]
                UPD_AGENT_STATUS[sync_agent_status]
                UPD_WF_EXPORT[sync_workflow_export]
            end
            
            HOT_MODIFIER[HotAgentModifier<br/>agent_modifier.py<br/>Runtime agent modification]
        end

        subgraph "Ontological Intelligence"
            ONTO_ROUTER[Ontology Router<br/>api/ontology]
            
            ONTO_ORCHESTRATOR[OntologicalOrchestrator<br/>ontological_orchestrator.py]
            
            subgraph "Intelligence Components"
                SEMANTIC_MGR[SemanticAgentManager<br/>semantic_agent_manager.py]
                INTEL_ENGINE[ContextualIntelligenceEngine<br/>contextual_intelligence.py]
            end
            
            subgraph "Semantic Analysis"
                SEM_CLASS[Semantic Classification]
                CAP_VECTOR[Capability Vector Extraction]
                DOMAIN_ALIGN[Domain Alignment Analysis]
                SKILL_TAX[Skill Taxonomy Building]
                COMPLEX_SCORE[Complexity Scoring]
                COLLAB_POT[Collaboration Potential]
                REASON_CAP[Reasoning Capabilities]
                ADAPT_CAP[Adaptation Capacity]
                SEM_FINGER[Semantic Fingerprinting]
            end
            
            subgraph "Contextual Intelligence"
                CTX_FIT[Contextual Fit Assessment]
                ORG_CULTURE[Organizational Culture Match]
                TEAM_COMP[Team Composition Analysis]
                SKILL_GAP[Skill Gap Identification]
                LOAD_BAL[Workload Balance Analysis]
            end
        end
    end

    subgraph "WebSocket Layer"
        WS_MGR[WebSocketManager<br/>websockets/langflow_bridge.py]
        
        subgraph "WebSocket Endpoints"
            WS_LF[/ws/langflow-bridge/{workflow_id}]
            WS_PHTN[/ws/phtn-frontend/{user_id}]
        end
        
        subgraph "Connection Management"
            WS_ACCEPT[Connection Accept<br/>WebSocket handshake]
            WS_RECEIVE[Message Receive Loop<br/>JSON parsing]
            WS_DISCONNECT[Disconnect Handler<br/>Cleanup]
        end
        
        subgraph "Message Routing"
            MSG_HANDLER_LF[LangFlow Message Handler]
            MSG_HANDLER_PHTN[PHTN Message Handler]
            
            subgraph "LangFlow Messages"
                MSG_WF_MOD[workflow_modified]
                MSG_NODE_EXEC[node_execution_request]
                MSG_WF_EXPORT[workflow_export]
                MSG_TEMPLATE[template_request]
                MSG_PING_LF[ping/pong]
            end
            
            subgraph "PHTN Messages"
                MSG_AGENT_EXEC[agent_execution_update]
                MSG_AGENT_CREATE[agent_created]
                MSG_SYNC_REQ[request_workflow_sync]
                MSG_PING_PHTN[ping/pong]
            end
        end
        
        subgraph "Broadcasting"
            BCAST_LF[Broadcast to LangFlow<br/>All connections]
            BCAST_PHTN[Broadcast to PHTN<br/>All connections]
            SEND_LF[Send to Specific LangFlow]
            SEND_PHTN[Send to Specific PHTN]
        end
    end

    subgraph "External Systems & Services"
        REDIS[(Redis Cache<br/>Optional)]
        
        subgraph "Redis Usage"
            REDIS_CACHE[Response Caching]
            REDIS_RATE[Rate Limit Counters]
            REDIS_SESSION[Session Storage]
            REDIS_QUEUE[Task Queue]
        end
        
        AZURE_VAULT[Azure Key Vault<br/>Secret Management]
        
        OTEL_COLLECTOR[OpenTelemetry Collector<br/>Trace aggregation]
        
        subgraph "Observability Backends"
            JAEGER[Jaeger<br/>Distributed tracing]
            APP_INSIGHTS[Azure Application Insights<br/>APM]
            PROM_SERVER[Prometheus Server<br/>Metrics storage]
            GRAFANA[Grafana<br/>Visualization]
        end
    end

    subgraph "Plugin System"
        PLUGIN_MGR[Plugin Manager<br/>core/loader.py]
        EXAMPLE_PLUGIN[Example Plugin<br/>plugins/example_plugin.py]
        OPENAI_PLUGIN_SYS[OpenAI Plugin<br/>plugins/openai_plugin.py]
        LANGWATCH_PLUGIN[LangWatch Plugin<br/>plugins/langwatch_plugin.py]
    end

    %% Request Flow
    CLIENT -->|HTTPS Request| LB
    LB -->|Forward| MW_CORS
    MW_CORS --> MW_TRUST
    MW_TRUST --> MW_GZIP
    MW_GZIP --> MW_SEC
    MW_SEC --> MW_METRICS
    MW_METRICS --> MW_CORE
    MW_CORE --> MW_AUTH
    MW_AUTH --> MW_RATE
    MW_RATE --> MW_REQ_ID
    
    MW_REQ_ID --> AUTH_ROUTER
    MW_REQ_ID --> TM_ROUTER
    MW_REQ_ID --> LANGFLOW_ROUTER
    MW_REQ_ID --> ONTO_ROUTER
    MW_REQ_ID --> DASH_ROUTER
    MW_REQ_ID --> CAT_AGENT

    %% WebSocket Flow
    CLIENT -->|WebSocket Upgrade| WS_MGR
    LANGFLOW_EXT -->|WebSocket Upgrade| WS_MGR
    WS_MGR --> WS_LF
    WS_MGR --> WS_PHTN
    WS_LF --> BRIDGE
    WS_PHTN --> BRIDGE

    %% Configuration
    SETTINGS --> CFG_APP
    SETTINGS --> CFG_SERVER
    SETTINGS --> CFG_DB
    SETTINGS --> CFG_REDIS
    SETTINGS --> CFG_SEC
    SETTINGS --> CFG_MON
    SETTINGS --> CFG_WORKER
    SETTINGS --> CFG_VAULT
    CONFIG_MGR --> VAULT_CLIENT
    VAULT_CLIENT --> AZURE_VAULT

    %% Lifecycle
    STARTUP --> DB_POOL
    STARTUP --> HEALTH_CHK
    STARTUP --> LIVE_UPDATER
    SHUTDOWN --> DB_POOL
    SHUTDOWN --> LIVE_UPDATER

    %% Database
    DB_POOL --> DB_CONN
    DB_CONN --> DB
    AUTH_REPO --> DB_POOL
    TM_REPO --> DB_POOL
    
    DB --> TBL_USERS
    DB --> TBL_ROLES
    DB --> TBL_PERMS
    DB --> TBL_TG
    DB --> TBL_TENANT
    DB --> TBL_DOMAIN
    DB --> TBL_TEAM
    DB --> TBL_PROJECT
    DB --> TBL_AGENT

    %% Auth Flow
    EP_LOGIN --> AUTH_SERVICE
    EP_EXT_AUTH --> AUTH_SERVICE
    AUTH_SERVICE --> AUTH_REPO
    AUTH_SERVICE --> JWT_UTILS
    AUTH_SERVICE --> PWD_HASH
    AUTH_SERVICE --> RATE_LIMIT
    AUTH_SERVICE --> ACCOUNT_LOCK
    
    MW_AUTH --> JWT_UTILS
    MW_AUTH --> AUTH_DEPS
    
    TM_ROUTER --> AUTH_DEPS
    ROUTE_TG --> PERM_CHECK
    ROUTE_TENANT --> PERM_CHECK
    ROUTE_DOMAIN --> PERM_CHECK

    %% SSO Integration
    EP_EXT_AUTH --> SSO_PROVIDERS

    %% Tenant Management
    TM_ROUTER --> ROUTE_TG
    TM_ROUTER --> ROUTE_TENANT
    TM_ROUTER --> ROUTE_DOMAIN
    TM_ROUTER --> ROUTE_TEAM
    TM_ROUTER --> ROUTE_USER
    TM_ROUTER --> ROUTE_PROJECT
    TM_ROUTER --> ROUTE_AGENT
    
    ROUTE_TG --> TM_SERVICE
    ROUTE_TENANT --> TM_SERVICE
    ROUTE_DOMAIN --> TM_SERVICE
    ROUTE_TEAM --> TM_SERVICE
    TM_SERVICE --> TM_REPO

    %% LangFlow Integration
    BRIDGE --> STATE_LF_CONN
    BRIDGE --> STATE_PHTN_CONN
    BRIDGE --> STATE_AGENT_WF
    BRIDGE --> STATE_WF_AGENTS
    BRIDGE --> STATE_ACTIVE_EXEC
    
    BRIDGE --> WF_SYNC_MGR
    WF_SYNC_MGR --> CONV_A2W
    WF_SYNC_MGR --> CONV_W2A
    CONV_A2W --> NODE_GEN
    CONV_A2W --> EDGE_GEN
    CONV_W2A --> CAP_EXTRACT
    CONV_W2A --> SKILL_EXTRACT
    CONV_W2A --> COMPLEX_ANALYZE
    
    BRIDGE --> LIVE_UPDATER
    LIVE_UPDATER --> UPD_QUEUE
    UPD_QUEUE --> UPD_PROCESSOR
    UPD_PROCESSOR --> UPD_AGENT_PARAM
    UPD_PROCESSOR --> UPD_WF_NODE
    UPD_PROCESSOR --> UPD_RT_EXEC
    
    UPD_AGENT_PARAM --> HOT_MODIFIER
    UPD_WF_NODE --> HOT_MODIFIER
    
    MSG_WF_MOD --> HOT_MODIFIER
    MSG_WF_MOD --> UPD_QUEUE
    MSG_WF_EXPORT --> CONV_W2A
    
    MSG_AGENT_EXEC --> STATE_ACTIVE_EXEC
    MSG_AGENT_EXEC --> BCAST_LF
    MSG_AGENT_CREATE --> CONV_A2W
    MSG_AGENT_CREATE --> BCAST_LF

    %% Ontology
    ONTO_ROUTER --> ONTO_ORCHESTRATOR
    ONTO_ORCHESTRATOR --> SEMANTIC_MGR
    ONTO_ORCHESTRATOR --> INTEL_ENGINE
    
    SEMANTIC_MGR --> SEM_CLASS
    SEMANTIC_MGR --> CAP_VECTOR
    SEMANTIC_MGR --> DOMAIN_ALIGN
    SEMANTIC_MGR --> SKILL_TAX
    SEMANTIC_MGR --> COMPLEX_SCORE
    
    INTEL_ENGINE --> CTX_FIT
    INTEL_ENGINE --> ORG_CULTURE
    INTEL_ENGINE --> TEAM_COMP
    INTEL_ENGINE --> SKILL_GAP

    %% Health & Metrics
    HEALTH_CHK --> HEALTH_DB
    HEALTH_CHK --> HEALTH_REDIS
    HEALTH_CHK --> HEALTH_SYS
    HEALTH_DB --> DB
    HEALTH_REDIS --> REDIS
    
    MW_METRICS --> METRIC_REQ_COUNT
    MW_METRICS --> METRIC_REQ_DUR
    MW_METRICS --> METRIC_ACTIVE
    MW_METRICS --> METRIC_REQ_SIZE
    MW_METRICS --> METRIC_RES_SIZE
    
    PROM_METRICS --> MONITORING_SYS
    METRIC_REQ_COUNT --> PROM_SERVER
    METRIC_REQ_DUR --> PROM_SERVER
    PROM_SERVER --> GRAFANA

    %% Telemetry
    MW_CORE --> LOGGER
    MW_CORE --> OTEL_TRACER
    MW_REQ_ID --> CTX_VARS
    OTEL_TRACER --> OTEL_COLLECTOR
    OTEL_COLLECTOR --> JAEGER
    OTEL_COLLECTOR --> APP_INSIGHTS
    
    %% Redis Integration
    REDIS_RATE --> REDIS
    REDIS_CACHE --> REDIS
    MW_RATE --> REDIS_RATE

    %% Plugins
    PLUGIN_MGR --> EXAMPLE_PLUGIN
    PLUGIN_MGR --> OPENAI_PLUGIN_SYS
    PLUGIN_MGR --> LANGWATCH_PLUGIN
    FINOPS_DASH --> OPENAI_PLUGIN_SYS

    %% Styling
    classDef client fill:#e1f5ff,stroke:#01579b,stroke-width:3px
    classDef middleware fill:#fff3e0,stroke:#e65100,stroke-width:2px
    classDef config fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    classDef database fill:#e8f5e9,stroke:#1b5e20,stroke-width:3px
    classDef api fill:#fff9c4,stroke:#f57f17,stroke-width:2px
    classDef auth fill:#fce4ec,stroke:#880e4f,stroke-width:2px
    classDef tenant fill:#e0f2f1,stroke:#004d40,stroke-width:2px
    classDef langflow fill:#f1f8e9,stroke:#33691e,stroke-width:2px
    classDef ontology fill:#fbe9e7,stroke:#bf360c,stroke-width:2px
    classDef websocket fill:#ede7f6,stroke:#311b92,stroke-width:2px
    classDef external fill:#eceff1,stroke:#263238,stroke-width:2px
    classDef health fill:#e8eaf6,stroke:#1a237e,stroke-width:2px
    
    class CLIENT,LANGFLOW_EXT,MONITORING_SYS,SSO_PROVIDERS client
    class MW_CORS,MW_TRUST,MW_GZIP,MW_SEC,MW_METRICS,MW_CORE,MW_AUTH,MW_RATE,MW_REQ_ID middleware
    class SETTINGS,CFG_APP,CFG_SERVER,CFG_DB,CFG_REDIS,CFG_SEC,CFG_MON,CFG_WORKER,CFG_VAULT,CONFIG_MGR,VAULT_CLIENT config
    class DB,DB_POOL,DB_CONN,TBL_USERS,TBL_ROLES,TBL_PERMS,TBL_TG,TBL_TENANT,TBL_DOMAIN,TBL_TEAM database
    class AUTH_ROUTER,EP_LOGIN,EP_EXT_AUTH,AUTH_SERVICE,AUTH_REPO,JWT_UTILS,PWD_HASH,AUTH_DEPS auth
    class TM_ROUTER,ROUTE_TG,ROUTE_TENANT,ROUTE_DOMAIN,ROUTE_TEAM,TM_SERVICE,TM_REPO,PERM_CHECK tenant
    class LANGFLOW_ROUTER,BRIDGE,WF_SYNC_MGR,LIVE_UPDATER,HOT_MODIFIER,CONV_A2W,CONV_W2A langflow
    class ONTO_ROUTER,ONTO_ORCHESTRATOR,SEMANTIC_MGR,INTEL_ENGINE,SEM_CLASS,CTX_FIT ontology
    class WS_MGR,WS_LF,WS_PHTN,MSG_HANDLER_LF,MSG_HANDLER_PHTN,BCAST_LF,BCAST_PHTN websocket
    class REDIS,AZURE_VAULT,OTEL_COLLECTOR,JAEGER,APP_INSIGHTS,PROM_SERVER,GRAFANA external
    class HEALTH_CHK,HEALTH_DB,HEALTH_REDIS,HEALTH_SYS,PROM_METRICS,METRIC_REQ_COUNT health
```

## Component Details

### 1. Application Entry Point (main.py)

**Responsibilities:**
- FastAPI application factory pattern
- Lifespan management (startup/shutdown)
- Middleware stack configuration
- Router registration
- Global exception handling
- Signal handlers for graceful shutdown

**Key Functions:**
- `create_application()`: FastAPI app factory
- `lifespan()`: Async context manager for startup/shutdown
- `setup_signal_handlers()`: SIGTERM/SIGINT handlers

**Startup Sequence:**
1. Initialize database connection pool
2. Initialize health checker
3. Start LangFlow live updater
4. Register signal handlers

**Shutdown Sequence:**
1. Stop live updater
2. Close database pool
3. Cleanup health checker

### 2. Configuration Layer (core/config.py)

**Nested Settings Structure:**
- `Settings`: Main configuration container
  - `AzureKeyVaultSettings`: Key Vault configuration
  - `DatabaseSettings`: PostgreSQL pool settings
  - `RedisSettings`: Cache and clustering
  - `SecuritySettings`: JWT, CORS, rate limits
  - `MonitoringSettings`: OTEL, Prometheus, Jaeger
  - `WorkerSettings`: Async task processing

**Configuration Sources (Priority Order):**
1. Environment variables
2. `.env` file
3. `config/{environment}.env` file
4. Azure Key Vault (if enabled)
5. Default values

**Secret Management:**
- `ConfigManager`: Abstracts secret retrieval
- `AzureKeyVaultClient`: Azure integration
- Environment variable fallback

### 3. Middleware Stack (Order Matters!)

**Request Pipeline (Top to Bottom):**
1. **CORSMiddleware**: Cross-origin resource sharing
2. **TrustedHostMiddleware**: Host validation
3. **GZipMiddleware**: Response compression (>1000 bytes)
4. **SecurityMiddleware**: Security headers (HSTS, CSP, X-Frame-Options)
5. **MetricsMiddleware**: Prometheus metrics collection
6. **CoreMiddleware**: Request/response logging
7. **AuthMiddleware**: JWT token validation (optional, disabled in dev)
8. **RateLimitMiddleware**: Request throttling (optional, disabled in dev)
9. **Request Correlation**: X-Request-ID, X-Correlation-ID injection

**Middleware Capabilities:**
- Path normalization for metrics (UUID → {uuid}, IDs → {id})
- Client IP extraction (X-Forwarded-For, X-Real-IP)
- Security header injection
- Active request tracking
- Request/response size histograms

### 4. Authentication & RBAC System

**13 Roles:**
- Platform Admin, Tenant Group Admin, Tenant Admin
- Domain Admin, Team Lead, Team Member
- Architect, Senior Developer, Developer
- Junior Developer, QA Engineer, DevOps Engineer, Product Owner

**61 Permissions (Hierarchical):**
- CAN_MANAGE_* (highest authority)
- CAN_EDIT_* (modify existing)
- CAN_VIEW_* (read-only)

**Permission Hierarchy:**
- `MANAGE` implies `EDIT` and `VIEW`
- `EDIT` implies `VIEW`

**Authentication Flow:**
1. Client sends credentials to `/api/v1/auth/user-login`
2. `AuthenticationService` validates credentials
3. Check account status (active, not deleted, not locked)
4. Verify password with bcrypt
5. Load roles and permissions from database
6. Retrieve hierarchical context (tenant group → tenant → domain → team)
7. Generate JWT token (24-hour expiration)
8. Create session record
9. Return token + user profile

**Authorization Flow:**
1. Client includes JWT in `Authorization: Bearer <token>` header
2. `AuthMiddleware` extracts and verifies token
3. `get_current_user` dependency decodes token
4. `require_permission` decorator checks user permissions
5. Permission hierarchy evaluation
6. Grant or deny access

**Security Features:**
- bcrypt password hashing (cost factor 12)
- Rate limiting (5 per email, 10 per IP, 15-minute window)
- Account lockout (5 failed attempts, 15-minute lockout)
- Audit logging (all login attempts)
- Session management (active session tracking)
- Generic error messages (prevent user enumeration)

### 5. Database Layer (PostgreSQL + asyncpg)

**Connection Pool Configuration:**
- Min connections: 5
- Max connections: 20
- Command timeout: 30 seconds
- Pool recycle: 3600 seconds
- Async operations with asyncpg

**19+ Tables:**

**Authentication Tables:**
- `phtnai_users`: User accounts with bcrypt passwords
- `phtnai_roles`: 13 role definitions
- `phtnai_permissions`: 61 permission definitions
- `phtnai_users_roles`: User-role assignments (many-to-many)
- `phtnai_roles_permissions`: Role-permission mappings
- `phtnai_groups`: User groups
- `phtnai_groups_users`: Group memberships
- `phtnai_groups_roles`: Group role assignments
- `phtnai_login_attempts`: Authentication audit log
- `phtnai_user_sessions`: Active user sessions

**Tenant Hierarchy Tables (8 Levels):**
1. `phtnai_platform`: Platform root (singleton)
2. `phtnai_tenant_group`: Organizations (e.g., "Citi Group")
3. `phtnai_tenant`: Business divisions (e.g., "USPB")
4. `phtnai_domain`: Departments (e.g., "PBWM")
5. `phtnai_team`: Working units (e.g., "Platform Team")
6. `phtnai_users`: Individual users (16 test users seeded)
7. `phtnai_project`: Projects within teams
8. `phtnai_agent_specification`: AI agent definitions

**Catalog Tables:**
- `phtnai_agent_catalog`: Agent templates
- `phtnai_tool_catalog`: Tool definitions
- `phtnai_model_catalog`: Model configurations

**Common Patterns:**
- UUIDs for primary keys (prevents enumeration)
- Soft deletes (`deleted_at` timestamp)
- Audit trails (`created_by`, `updated_by`, `deleted_by`)
- Optimistic locking (`version` column)
- Foreign key constraints (referential integrity)

### 6. API Layer - 10+ Routers

**Core Routers (/api/v1):**
- **auth_router**: Authentication endpoints
- **rest_router**: General REST API
- **sse_router**: Server-Sent Events
- **ai_router**: AI conversation endpoints
- **config_router**: System configuration
- **users_router**: User management

**Dashboard Routers (/api/v1):**
- **dashboard_router**: General dashboards
- **finops_router**: FinOps usage tracking
- **finops_dashboard_router**: FinOps cost analytics (uses OpenAI plugin)
- **techops_router**: TechOps operational metrics

**Catalog Routers:**
- **simple_agent_catalog_router**: Agent template CRUD
- **tool_catalog_router**: Tool definition management
- **model_catalog_router**: Model configuration
- **ontology_catalog_router**: Ontology management

**Tenant Management Router (Hierarchical):**
- `/platform/tenant-groups`: Platform admin operations
- `/organization/tenants`: Tenant group admin operations
- `/tenant/domains`: Tenant admin operations
- `/domain/teams`: Domain admin operations
- `/team/users`: Team admin operations
- `/workspace/projects`: User workspace
- `/workspace/agents`: AI agent specifications

**LangFlow Router (/api/v1/langflow):**
- `POST /register-agent-workflow`: Link agent to workflow
- `GET /bridge-status`: Bridge health and statistics
- `GET /active-agents`: List active agents
- `GET /workflows`: List workflows

**Ontology Router:**
- Semantic agent analysis
- Contextual intelligence assessment
- Intelligent agent onboarding
- Organizational integration planning

### 7. LangFlow Integration Architecture

**Three Core Components:**

**A. LangFlowBridge (bidirectional_bridge.py)**
- **Purpose**: Main WebSocket orchestrator
- **Responsibilities**:
  - Manage WebSocket connections (LangFlow + PHTN Frontend)
  - Route messages bidirectionally
  - Maintain agent-workflow mappings
  - Track active executions
  - Broadcast updates to all connected clients

- **State Management** (In-Memory):
  - `langflow_connections`: Set of LangFlow WebSocket connections
  - `phtn_frontend_connections`: Set of PHTN frontend connections
  - `agent_workflows`: Dict[agent_id → workflow_id]
  - `workflow_agents`: Dict[workflow_id → Set[agent_ids]]
  - `active_executions`: Dict[agent_id → execution_state]
  - `connection_metadata`: Dict[conn_id → metadata]

- **Message Types Handled**:
  - From LangFlow: `workflow_modified`, `node_execution_request`, `workflow_export`, `template_request`, `ping`
  - From PHTN: `agent_execution_update`, `agent_created`, `request_workflow_sync`, `ping`

**B. WorkflowSyncManager (workflow_sync.py)**
- **Purpose**: Bidirectional conversion between agents and workflows
- **Capabilities**:
  - `export_agent_to_workflow()`: PHTN agent → LangFlow workflow JSON
  - `import_workflow_to_agent()`: LangFlow workflow → PHTN agent spec
  - Node creation from agent capabilities
  - Edge creation from agent dependencies
  - Capability extraction from workflow nodes
  - Skill inference from node types
  - Complexity analysis (Junior/Mid/Senior/Lead)

- **State Management**:
  - `workflow_cache`: Dict[workflow_id → workflow definition]
  - `sync_history`: Dict[workflow_id → List[sync records]] (last 50 kept)

**C. LiveUpdater (live_updater.py)**
- **Purpose**: Asynchronous update processor
- **Architecture**:
  - Background asyncio task running continuously
  - Queue-based update processing
  - Subscriber notification system

- **Update Types**:
  - `agent_parameter_sync`: Parameter updates
  - `workflow_node_sync`: Node configuration changes
  - `real_time_execution`: Execution state updates
  - `batch_update`: Multiple updates at once
  - `agent_status_sync`: Agent status changes
  - `workflow_export_sync`: Workflow export operations

- **Flow**:
  1. Update queued via `queue_update()`
  2. Processor picks up from queue
  3. Route to appropriate handler
  4. Apply modification via `HotAgentModifier`
  5. Notify subscribers
  6. Broadcast results

**Hot Modification System:**
- `HotAgentModifier`: Applies changes to running agents without restart
- Handles parameter updates, workflow step updates
- Notifies all connected clients of changes
- Error handling with rollback capability

### 8. Ontological Intelligence System

**Two Main Components:**

**A. SemanticAgentManager**
- **Semantic Analysis Functions**:
  - `analyze_agent_semantics()`: Comprehensive semantic analysis
  - `_determine_semantic_class()`: Classify agent type
  - `_extract_capability_vector()`: Numerical capability representation
  - `_analyze_domain_alignment()`: Domain expertise assessment
  - `_build_skill_taxonomy()`: Hierarchical skill organization
  - `_calculate_complexity_score()`: Agent complexity metric
  - `_assess_collaboration_potential()`: Team compatibility
  - `_analyze_reasoning_capabilities()`: Logical reasoning assessment
  - `_assess_adaptation_capacity()`: Learning potential
  - `_generate_semantic_fingerprint()`: Unique agent signature

- **Semantic Rules Engine**:
  - Skill complementarity detection
  - Experience hierarchy (mentor relationships)
  - Domain expertise identification

**B. ContextualIntelligenceEngine**
- **Contextual Assessment**:
  - `assess_contextual_fit()`: Organizational culture match
  - `assess_organizational_culture()`: Culture compatibility
  - `analyze_team_composition()`: Team dynamics analysis
  - `identify_skill_gaps()`: Missing competencies
  - `analyze_workload_balance()`: Capacity planning

**C. OntologicalOrchestrator**
- **Intelligent Onboarding Process** (5 Phases):
  1. **Semantic Analysis**: Analyze agent semantics
  2. **Contextual Assessment**: Evaluate organizational fit
  3. **Integration Planning**: Plan organizational integration
  4. **Placement Recommendation**: Recommend optimal placement
  5. **Orchestration Strategy**: Design execution strategy

### 9. WebSocket Layer

**Endpoints:**
- `/ws/langflow-bridge/{workflow_id}`: LangFlow connections
- `/ws/phtn-frontend/{user_id}`: PHTN frontend connections

**Connection Lifecycle:**
1. **Handshake**: WebSocket upgrade
2. **Accept**: Connection accepted, added to pool
3. **Initial State**: Send current bridge status
4. **Message Loop**: Continuous receive/send
5. **Disconnect**: Cleanup metadata, remove from pool

**Message Format:**
```json
{
  "type": "message_type",
  "data": {},
  "timestamp": "ISO8601"
}
```

**Broadcasting Strategy:**
- `broadcast_to_langflow()`: Send to all LangFlow connections
- `broadcast_to_phtn_frontend()`: Send to all PHTN connections
- `send_to_langflow()`: Send to specific LangFlow connection
- `send_to_phtn_frontend()`: Send to specific PHTN connection

**Error Handling:**
- Automatic disconnect on `WebSocketDisconnect`
- Cleanup of connection metadata
- Error logging with context
- Graceful degradation

### 10. Health & Monitoring System

**Health Checks:**
- **System Health**: CPU, memory, disk usage
- **Database Health**: Connection + query execution
- **Redis Health**: Ping check (optional)

**Health Endpoints:**
- `GET /health`: Comprehensive health check
- `GET /health/ready`: Readiness probe (Kubernetes)
- `GET /health/live`: Liveness probe (Kubernetes)

**Prometheus Metrics:**
- `http_requests_total`: Request counter (by method, endpoint, status)
- `http_request_duration_seconds`: Request duration histogram
- `http_active_requests`: Active request gauge
- `http_request_size_bytes`: Request size histogram
- `http_response_size_bytes`: Response size histogram

**OpenTelemetry:**
- **Tracing**: Distributed trace collection
- **Spans**: Request spans with attributes
- **Context Propagation**: Correlation across services
- **Exporters**: Jaeger, Azure Application Insights

**Telemetry Components:**
- **Structlog**: JSON-formatted logging
- **Context Variables**: request_id, correlation_id, user_id
- **Automatic Instrumentation**: FastAPI, HTTPX, Redis

### 11. External Systems Integration

**Redis (Optional):**
- Response caching
- Rate limit counters
- Session storage
- Task queue (Celery)

**Azure Key Vault:**
- Secret management
- Credential rotation
- Environment-based secrets

**OpenAI:**
- Cost tracking via OpenAI API
- Usage analytics
- FinOps dashboard integration

**SSO Providers:**
- Okta integration
- Azure AD integration
- Google Workspace integration
- SAML support

### 12. Security Features

**Defense in Depth:**
1. **Network Layer**: HTTPS only, trusted host validation
2. **Application Layer**: CORS, security headers
3. **Authentication Layer**: JWT tokens, bcrypt passwords
4. **Authorization Layer**: RBAC with 61 permissions
5. **Rate Limiting**: IP and email-based throttling
6. **Audit Layer**: Comprehensive logging

**Security Headers:**
- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `X-XSS-Protection: 1; mode=block`
- `Strict-Transport-Security: max-age=31536000`
- `Content-Security-Policy: default-src 'self'`
- `Permissions-Policy: camera=(), microphone=()`

**Data Protection:**
- Password hashing (bcrypt, cost 12)
- JWT token signing (HS256)
- Account lockout (5 attempts, 15-minute lockout)
- Generic error messages (prevent enumeration)
- UUIDs for primary keys (prevent enumeration)

### 13. Performance Optimizations

**Database:**
- Connection pooling (5-20 connections)
- Prepared statements (asyncpg)
- Indexed foreign keys
- Query optimization

**Caching:**
- Redis caching (optional)
- Semantic analysis caching
- Workflow caching

**WebSocket:**
- Connection pooling
- Message batching
- Broadcast optimization

**API:**
- GZip compression (>1000 bytes)
- Response streaming (SSE)
- Pagination (skip/limit)

### 14. Deployment Configuration

**Uvicorn Settings:**
- Host: 0.0.0.0
- Port: 5000
- Workers: 1 (use external process manager for scaling)
- Proxy headers: Enabled
- Reload: Development only
- Access log: Development only

**VM Deployment:**
- Deployment target: VM (always running)
- Suitable for WebSocket connections
- Maintains state in server memory
- Long-running operations support

### 15. Error Handling & Logging

**Global Exception Handler:**
- Catches all unhandled exceptions
- Returns structured JSON error response
- Includes request_id for tracing
- Logs with full context

**Logging Levels:**
- DEBUG: Detailed diagnostic information
- INFO: General informational messages
- WARNING: Warning messages (potential issues)
- ERROR: Error messages (failures)
- CRITICAL: Critical issues (system failure)

**Structured Logging:**
- JSON format for machine parsing
- Contextual fields (method, path, user_id)
- Correlation IDs for request tracing
- Exception stack traces

### 16. Data Flow Examples

**Login Flow:**
```
Client → HTTPS → Load Balancer → Middleware Stack → Auth Router
  → Auth Service → Auth Repository → Database
  → JWT Utils (create token) → Response
  → Middleware Stack → Client
```

**Agent Creation Flow:**
```
Client → Auth → Tenant Router → Permission Check
  → Tenant Service → Tenant Repository → Database
  → Ontology Orchestrator → Semantic Analysis
  → Contextual Intelligence → Integration Planning
  → Response → Client
```

**LangFlow Workflow Modification Flow:**
```
LangFlow → WebSocket → Bridge → Handle Message
  → Hot Modifier → Update Agent
  → Live Updater → Queue Update
  → Broadcast to PHTN → WebSocket → PHTN Frontend
```

**Health Check Flow:**
```
Monitoring → HTTP GET /health → Health Checker
  → Database Health → Query Database → Result
  → Redis Health → Ping Redis → Result
  → System Health → CPU/Memory/Disk → Result
  → Aggregate Results → JSON Response → Monitoring
```

## Key Design Patterns

1. **Factory Pattern**: `create_application()` for FastAPI app creation
2. **Repository Pattern**: Data access abstraction (AuthRepository, TenantManagementRepository)
3. **Service Pattern**: Business logic layer (AuthenticationService, TenantManagementService)
4. **Dependency Injection**: FastAPI dependencies for auth and repositories
5. **Observer Pattern**: Live updater subscriber system
6. **Bridge Pattern**: LangFlow bidirectional bridge
7. **Singleton Pattern**: Global bridge, sync manager, live updater instances
8. **Strategy Pattern**: Multiple authentication strategies (internal, SSO)
9. **Decorator Pattern**: Permission decorators (`@require_permission`)
10. **Context Manager Pattern**: Lifespan management, database connections

## Critical Paths

**Authentication Critical Path:**
1. Receive login request
2. Validate credentials
3. Load roles and permissions
4. Generate JWT token
5. Create session
6. Return token

**Request Critical Path:**
1. HTTPS request received
2. Pass through middleware stack
3. JWT validation (if auth enabled)
4. Route to appropriate handler
5. Permission check (if required)
6. Execute business logic
7. Return response
8. Metrics collection

**WebSocket Critical Path:**
1. WebSocket upgrade request
2. Connection acceptance
3. Add to connection pool
4. Send initial state
5. Continuous message loop
6. Disconnect and cleanup

## Scalability Considerations

**Horizontal Scaling:**
- Stateless request handlers (except WebSocket)
- External session storage (Redis)
- Database connection pooling
- Load balancer distribution

**Vertical Scaling:**
- Async I/O (asyncio, asyncpg)
- Connection pooling
- Efficient serialization
- Caching layers

**WebSocket Scaling:**
- Sticky sessions required
- Redis pub/sub for cross-instance communication
- Connection state sharding
- Graceful degradation

## Monitoring & Observability

**Three Pillars:**
1. **Logs**: Structured JSON logs with context
2. **Metrics**: Prometheus metrics (RED pattern)
3. **Traces**: OpenTelemetry distributed tracing

**Observability Stack:**
- Structlog → CloudWatch Logs
- Prometheus → Grafana dashboards
- OpenTelemetry → Jaeger/App Insights
- Health checks → Monitoring alerts

## Security Best Practices

1. **Authentication**: Strong passwords, MFA support, SSO integration
2. **Authorization**: Fine-grained RBAC, permission hierarchy
3. **Data Protection**: Encryption at rest and in transit
4. **Audit Logging**: Comprehensive audit trails
5. **Rate Limiting**: Prevent abuse and DDoS
6. **Security Headers**: Multiple layers of protection
7. **Input Validation**: Schema validation with Pydantic
8. **Error Handling**: Generic error messages (no information leakage)
9. **Secret Management**: Azure Key Vault integration
10. **Dependency Updates**: Regular security patches

---

**Document Version**: 1.0  
**Last Updated**: 2025-10-29  
**Status**: Production Ready
