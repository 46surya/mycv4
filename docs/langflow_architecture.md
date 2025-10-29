# LangFlow Integration Architecture - Low-Level Diagram

```mermaid
graph TB
    subgraph "External Systems"
        LF[LangFlow Instance]
        PHTN_FE[PHTN Frontend UI]
    end

    subgraph "FastAPI Server - Port 5000"
        subgraph "API Layer - /api/v1/langflow"
            REST[REST Endpoints]
            REST_REG[POST /register-agent-workflow]
            REST_STATUS[GET /bridge-status]
            REST_AGENTS[GET /active-agents]
            REST_WORKFLOWS[GET /workflows]
        end

        subgraph "WebSocket Layer - api/websockets"
            WS_MGR[WebSocketManager]
            WS_LF_POOL[LangFlow Connection Pool]
            WS_PHTN_POOL[PHTN Frontend Connection Pool]
            WS_META[Connection Metadata Store]
        end

        subgraph "Core Integration - api/langflow_integration"
            BRIDGE[LangFlowBridge<br/>bidirectional_bridge.py]
            SYNC_MGR[WorkflowSyncManager<br/>workflow_sync.py]
        end

        subgraph "Hot Modification - api/services/hot_modification"
            UPDATER[LiveUpdater<br/>live_updater.py]
            MODIFIER[HotAgentModifier<br/>agent_modifier.py]
            UPDATE_QUEUE[Update Queue<br/>asyncio.Queue]
        end

        subgraph "State Management - In-Memory"
            LF_CONNS[langflow_connections: Set[WebSocket]]
            PHTN_CONNS[phtn_frontend_connections: Set[WebSocket]]
            AGENT_WF_MAP[agent_workflows: Dict[agent_id, workflow_id]]
            WF_AGENTS_MAP[workflow_agents: Dict[workflow_id, Set[agent_ids]]]
            ACTIVE_EXEC[active_executions: Dict[agent_id, execution_state]]
            CONN_META[connection_metadata: Dict[conn_id, metadata]]
            WF_CACHE[workflow_cache: Dict[workflow_id, workflow]]
            SYNC_HIST[sync_history: Dict[workflow_id, List[sync_records]]]
            ACTIVE_UPD[active_updates: Dict[update_id, update_data]]
        end

        subgraph "Message Handlers"
            HANDLE_LF[handle_langflow_message]
            HANDLE_PHTN[handle_phtn_message]
            
            subgraph "LangFlow Message Types"
                MSG_WF_MOD[workflow_modified]
                MSG_NODE_EXEC[node_execution_request]
                MSG_WF_EXPORT[workflow_export]
                MSG_TEMPLATE[template_request]
                MSG_PING_LF[ping]
            end

            subgraph "PHTN Message Types"
                MSG_AGENT_EXEC[agent_execution_update]
                MSG_AGENT_CREATE[agent_created]
                MSG_SYNC_REQ[request_workflow_sync]
                MSG_PING_PHTN[ping]
            end
        end

        subgraph "Update Processing"
            PROC_AGENT_PARAM[sync_agent_parameters]
            PROC_WF_NODE[sync_workflow_node]
            PROC_RT_EXEC[handle_real_time_execution]
            PROC_BATCH[handle_batch_update]
            PROC_AGENT_STATUS[sync_agent_status]
            PROC_WF_EXPORT[sync_workflow_export]
        end

        subgraph "Workflow Conversion"
            EXPORT_A2W[export_agent_to_workflow]
            IMPORT_W2A[import_workflow_to_agent]
            CREATE_NODES[create_nodes_from_agent_spec]
            CREATE_EDGES[create_edges_from_nodes]
            EXTRACT_CAP[extract_capabilities_from_nodes]
            EXTRACT_SKILLS[extract_skills_from_workflow]
            ANALYZE_COMPLEX[analyze_workflow_complexity]
        end

        subgraph "Broadcasting"
            BCAST_LF[broadcast_to_langflow]
            BCAST_PHTN[broadcast_to_phtn_frontend]
            SEND_LF[send_to_langflow]
            SEND_PHTN[send_to_phtn_frontend]
        end
    end

    subgraph "Agent System"
        AGENTS[PHTN AI Agents]
        AGENT_EXEC_ENGINE[Agent Execution Engine]
    end

    subgraph "Database - PostgreSQL"
        DB_AGENTS[(agents table)]
        DB_WORKFLOWS[(workflows table)]
        DB_EXEC_HISTORY[(execution_history)]
    end

    %% WebSocket Connections
    LF -->|WebSocket Connect<br/>workflow_id| WS_MGR
    PHTN_FE -->|WebSocket Connect<br/>user_id| WS_MGR
    
    WS_MGR -->|connect_langflow| WS_LF_POOL
    WS_MGR -->|connect_phtn_frontend| WS_PHTN_POOL
    WS_MGR -->|Store metadata| WS_META
    
    WS_LF_POOL -->|Forward messages| BRIDGE
    WS_PHTN_POOL -->|Forward messages| BRIDGE
    
    %% REST API Connections
    PHTN_FE -->|HTTP POST/GET| REST
    REST_REG --> BRIDGE
    REST_STATUS --> BRIDGE
    REST_AGENTS --> BRIDGE
    REST_WORKFLOWS --> SYNC_MGR

    %% Bridge to State
    BRIDGE --> LF_CONNS
    BRIDGE --> PHTN_CONNS
    BRIDGE --> AGENT_WF_MAP
    BRIDGE --> WF_AGENTS_MAP
    BRIDGE --> ACTIVE_EXEC
    BRIDGE --> CONN_META

    %% Message Handling Flow
    WS_LF_POOL -->|Receive JSON| HANDLE_LF
    WS_PHTN_POOL -->|Receive JSON| HANDLE_PHTN
    
    HANDLE_LF --> MSG_WF_MOD
    HANDLE_LF --> MSG_NODE_EXEC
    HANDLE_LF --> MSG_WF_EXPORT
    HANDLE_LF --> MSG_TEMPLATE
    HANDLE_LF --> MSG_PING_LF
    
    HANDLE_PHTN --> MSG_AGENT_EXEC
    HANDLE_PHTN --> MSG_AGENT_CREATE
    HANDLE_PHTN --> MSG_SYNC_REQ
    HANDLE_PHTN --> MSG_PING_PHTN

    %% Message Processing
    MSG_WF_MOD -->|Trigger hot mod| MODIFIER
    MSG_WF_MOD -->|Queue update| UPDATE_QUEUE
    MSG_NODE_EXEC -->|Broadcast| BCAST_PHTN
    MSG_WF_EXPORT -->|Convert| IMPORT_W2A
    MSG_TEMPLATE -->|Generate| BRIDGE
    
    MSG_AGENT_EXEC -->|Update state| ACTIVE_EXEC
    MSG_AGENT_EXEC -->|Broadcast| BCAST_LF
    MSG_AGENT_CREATE -->|Notify| BCAST_LF
    MSG_SYNC_REQ -->|Request sync| BCAST_LF

    %% Hot Modification Flow
    MODIFIER -->|Apply changes| AGENTS
    MODIFIER -->|Notify| BCAST_PHTN
    
    %% Live Updater Flow
    UPDATE_QUEUE -->|Process| UPDATER
    UPDATER --> PROC_AGENT_PARAM
    UPDATER --> PROC_WF_NODE
    UPDATER --> PROC_RT_EXEC
    UPDATER --> PROC_BATCH
    UPDATER --> PROC_AGENT_STATUS
    UPDATER --> PROC_WF_EXPORT
    
    UPDATER --> ACTIVE_UPD
    PROC_AGENT_PARAM --> MODIFIER
    PROC_WF_NODE --> MODIFIER
    PROC_RT_EXEC --> BCAST_LF
    PROC_RT_EXEC --> BCAST_PHTN
    PROC_AGENT_STATUS --> ACTIVE_EXEC
    PROC_WF_EXPORT --> IMPORT_W2A

    %% Workflow Sync Manager
    SYNC_MGR --> WF_CACHE
    SYNC_MGR --> SYNC_HIST
    
    EXPORT_A2W --> CREATE_NODES
    EXPORT_A2W --> CREATE_EDGES
    CREATE_NODES --> WF_CACHE
    CREATE_EDGES --> WF_CACHE
    
    IMPORT_W2A --> EXTRACT_CAP
    IMPORT_W2A --> EXTRACT_SKILLS
    IMPORT_W2A --> ANALYZE_COMPLEX

    %% Agent Integration
    MSG_AGENT_CREATE -->|Create workflow| EXPORT_A2W
    AGENTS -->|Execution updates| MSG_AGENT_EXEC
    AGENT_EXEC_ENGINE -->|Status changes| UPDATER

    %% Broadcasting
    BCAST_LF -->|Send to all| WS_LF_POOL
    BCAST_PHTN -->|Send to all| WS_PHTN_POOL
    SEND_LF -->|Send to one| WS_LF_POOL
    SEND_PHTN -->|Send to one| WS_PHTN_POOL
    
    WS_LF_POOL -->|WebSocket Send| LF
    WS_PHTN_POOL -->|WebSocket Send| PHTN_FE

    %% Database Persistence
    SYNC_MGR -.->|Persist workflows| DB_WORKFLOWS
    BRIDGE -.->|Log executions| DB_EXEC_HISTORY
    AGENTS -.->|Read/Write| DB_AGENTS

    %% Styling
    classDef external fill:#e1f5ff,stroke:#01579b,stroke-width:2px
    classDef api fill:#fff3e0,stroke:#e65100,stroke-width:2px
    classDef websocket fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    classDef core fill:#e8f5e9,stroke:#1b5e20,stroke-width:2px
    classDef state fill:#fff9c4,stroke:#f57f17,stroke-width:2px
    classDef handler fill:#fce4ec,stroke:#880e4f,stroke-width:2px
    classDef db fill:#e0f2f1,stroke:#004d40,stroke-width:2px
    
    class LF,PHTN_FE external
    class REST,REST_REG,REST_STATUS,REST_AGENTS,REST_WORKFLOWS api
    class WS_MGR,WS_LF_POOL,WS_PHTN_POOL,WS_META websocket
    class BRIDGE,SYNC_MGR,UPDATER,MODIFIER core
    class LF_CONNS,PHTN_CONNS,AGENT_WF_MAP,WF_AGENTS_MAP,ACTIVE_EXEC,CONN_META,WF_CACHE,SYNC_HIST,ACTIVE_UPD state
    class HANDLE_LF,HANDLE_PHTN,MSG_WF_MOD,MSG_NODE_EXEC,MSG_WF_EXPORT,MSG_TEMPLATE,MSG_PING_LF,MSG_AGENT_EXEC,MSG_AGENT_CREATE,MSG_SYNC_REQ,MSG_PING_PHTN handler
    class DB_AGENTS,DB_WORKFLOWS,DB_EXEC_HISTORY db
```

## Component Descriptions

### External Systems
- **LangFlow Instance**: Visual workflow editor (external system)
- **PHTN Frontend UI**: PHTN platform web interface

### WebSocket Layer
- **WebSocketManager**: Manages all WebSocket connections
- **Connection Pools**: Separate pools for LangFlow and PHTN connections
- **Connection Metadata Store**: Tracks connection info (IDs, types, timestamps)

### Core Integration Components

#### LangFlowBridge
Main orchestrator handling:
- WebSocket connection lifecycle
- Message routing between LangFlow and PHTN
- Agent-workflow relationship management
- Real-time state synchronization
- Broadcasting to all connected clients

#### WorkflowSyncManager
Bidirectional conversion between:
- PHTN agent specifications → LangFlow workflows
- LangFlow workflows → PHTN agent specifications
- Node/edge creation and analysis
- Capability extraction and skill inference
- Workflow complexity analysis

#### LiveUpdater
Asynchronous update processor:
- Queue-based update processing
- Real-time parameter synchronization
- Batch update handling
- Subscriber notification system
- Update history tracking

### State Management (In-Memory)

All state is maintained in memory for performance:

1. **Connection State**
   - `langflow_connections`: Active LangFlow WebSocket connections
   - `phtn_frontend_connections`: Active PHTN frontend connections
   - `connection_metadata`: Connection details and timestamps

2. **Mapping State**
   - `agent_workflows`: agent_id → workflow_id mapping
   - `workflow_agents`: workflow_id → Set of agent_ids
   - `active_executions`: agent_id → current execution state

3. **Workflow State**
   - `workflow_cache`: Cached workflow definitions
   - `sync_history`: History of workflow synchronizations

4. **Update State**
   - `active_updates`: Currently processing updates
   - Update queue for asynchronous processing

### Message Types

#### From LangFlow
- `workflow_modified`: Workflow structure changed
- `node_execution_request`: Execute specific node
- `workflow_export`: Export workflow to agent
- `template_request`: Request workflow template
- `ping`: Connection health check

#### From PHTN Frontend
- `agent_execution_update`: Agent execution progress
- `agent_created`: New agent created
- `request_workflow_sync`: Sync workflow with agent
- `ping`: Connection health check

### Update Processing Types
- `agent_parameter_sync`: Parameter updates
- `workflow_node_sync`: Node configuration changes
- `real_time_execution`: Execution state updates
- `batch_update`: Multiple updates at once
- `agent_status_sync`: Agent status changes
- `workflow_export_sync`: Workflow export operations

### API Endpoints
- `POST /api/v1/langflow/register-agent-workflow`: Register agent-workflow relationship
- `GET /api/v1/langflow/bridge-status`: Get bridge health and statistics
- `GET /api/v1/langflow/active-agents`: List active agents
- `GET /api/v1/langflow/workflows`: List workflows

### Data Flow

1. **LangFlow → PHTN**
   - LangFlow sends workflow modifications via WebSocket
   - Bridge receives and routes to appropriate handler
   - Hot modification system applies changes to running agents
   - Changes broadcast to PHTN frontend for UI updates

2. **PHTN → LangFlow**
   - PHTN creates new agent
   - Agent spec converted to LangFlow workflow
   - Workflow sent to LangFlow for visualization
   - Execution updates stream back in real-time

3. **Bidirectional Sync**
   - Changes in either system trigger updates in the other
   - State maintained in memory for instant access
   - History tracked for debugging and rollback

### Hot Modification System
- Receives workflow changes from LangFlow
- Identifies affected running agents
- Applies modifications without stopping agents
- Notifies all connected clients of changes
- Handles errors gracefully with rollback capability

### Workflow Conversion

#### Agent → Workflow
1. Extract agent capabilities and skills
2. Create input/output nodes
3. Generate processing nodes from capabilities
4. Add decision nodes for complex logic
5. Connect nodes with edges
6. Package as LangFlow-compatible JSON

#### Workflow → Agent
1. Analyze workflow structure
2. Extract capabilities from processing nodes
3. Infer skills from node types and labels
4. Calculate complexity score
5. Determine experience level
6. Generate agent specification

### Performance Optimizations
- In-memory state for instant lookups
- Asynchronous queue for update processing
- WebSocket broadcasting for real-time updates
- Connection pooling for efficiency
- Subscriber pattern for event handling
- Batch update support for efficiency
