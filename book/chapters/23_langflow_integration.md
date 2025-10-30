# Chapter 23: LangFlow Integration - AI Agent Execution

**Chapter Goal:** Master PHTN's LangFlow integration for AI agent execution and real-time updates.

**Time to Complete:** 1-2 weeks  
**Hands-On Projects:** 4  
**Exercises:** 12  

---

## Table of Contents
23.1 What is LangFlow?  
23.2 PHTN-LangFlow Architecture  
23.3 WebSocket Communication  
23.4 Agent Execution Flow  
23.5 Real-Time Updates  
23.6 Error Handling  
23.7 LangFlow API Integration  
23.8 Complete Implementation  
23.9 Hands-On Projects  
23.10 Key Takeaways  

---

## 23.1 What is LangFlow?

### LangFlow Overview

**LangFlow** = Visual builder for AI workflows (like Zapier for AI)

**Features:**
- Drag-and-drop interface
- Pre-built components (LLMs, tools, chains)
- Visual flow editor
- Real-time execution
- Component library

**Example Flow:**
```
User Input → Prompt Template → OpenAI → Response Parser → Output
```

### PHTN + LangFlow

**PHTN** manages:
- Multi-tenant isolation
- User authentication
- Permission management
- Agent metadata
- Execution history

**LangFlow** manages:
- Flow execution
- Component orchestration
- LLM calls
- Tool execution

---

## 23.2 PHTN-LangFlow Architecture

### System Architecture

```
┌─────────────────────┐
│   Frontend (React)  │
│                     │
│  - Agent Builder    │
│  - Flow Editor      │
│  - Execution View   │
└──────────┬──────────┘
           │ HTTP/WebSocket
           ↓
┌─────────────────────┐
│  PHTN Middleware    │
│                     │
│  - Auth/RBAC        │
│  - Multi-tenant     │
│  - Agent CRUD       │
│  - Context          │
└──────────┬──────────┘
           │ WebSocket
           ↓
┌─────────────────────┐
│  LangFlow Instance  │
│                     │
│  - Flow Execution   │
│  - Component Mgmt   │
│  - LLM Integration  │
└─────────────────────┘
```

### Communication Flow

```
1. User creates agent in PHTN
2. PHTN stores agent metadata
3. PHTN connects to LangFlow via WebSocket
4. User executes agent
5. PHTN sends execution request to LangFlow
6. LangFlow executes flow
7. LangFlow streams results via WebSocket
8. PHTN relays to user WebSocket
9. PHTN stores execution history
```

---

## 23.3 WebSocket Communication

### PHTN WebSocket Manager

```python
class LangFlowWebSocketManager:
    """Manage WebSocket connection to LangFlow"""
    
    def __init__(self, langflow_url: str):
        self.langflow_url = langflow_url
        self.connection: Optional[WebSocket] = None
        self.connected = False
    
    async def connect(self):
        """Connect to LangFlow WebSocket"""
        try:
            self.connection = await websockets.connect(
                f"{self.langflow_url}/api/v1/ws"
            )
            self.connected = True
            logger.info("Connected to LangFlow")
        except Exception as e:
            logger.error(f"Failed to connect to LangFlow: {e}")
            raise
    
    async def send_message(self, message: dict):
        """Send message to LangFlow"""
        if not self.connected:
            await self.connect()
        
        await self.connection.send(json.dumps(message))
    
    async def receive_message(self) -> dict:
        """Receive message from LangFlow"""
        message = await self.connection.recv()
        return json.loads(message)
    
    async def execute_flow(
        self,
        flow_id: str,
        input_data: dict,
        execution_id: str
    ):
        """Execute LangFlow flow"""
        message = {
            "type": "execute",
            "flow_id": flow_id,
            "input": input_data,
            "execution_id": execution_id
        }
        
        await self.send_message(message)
    
    async def listen(self, callback):
        """Listen for messages from LangFlow"""
        while self.connected:
            try:
                message = await self.receive_message()
                await callback(message)
            except Exception as e:
                logger.error(f"Error receiving message: {e}")
                self.connected = False
                break

# Global manager
langflow_manager = LangFlowWebSocketManager(LANGFLOW_URL)
```

### Bidirectional WebSocket Bridge

```python
class WebSocketBridge:
    """Bridge between user WebSocket and LangFlow WebSocket"""
    
    def __init__(self):
        self.user_connections: Dict[str, WebSocket] = {}
        self.execution_user_map: Dict[str, str] = {}  # execution_id -> user_id
    
    async def connect_user(self, user_id: str, websocket: WebSocket):
        """Connect user WebSocket"""
        await websocket.accept()
        self.user_connections[user_id] = websocket
    
    def disconnect_user(self, user_id: str):
        """Disconnect user"""
        if user_id in self.user_connections:
            del self.user_connections[user_id]
    
    async def execute_agent(
        self,
        agent: Agent,
        input_data: dict,
        user_id: str
    ) -> str:
        """Execute agent and bridge communication"""
        
        # Create execution record
        execution_id = str(uuid.uuid4())
        execution = AgentExecution(
            execution_id=execution_id,
            agent_id=agent.agent_id,
            user_id=user_id,
            input_data=input_data,
            started_at=datetime.utcnow(),
            status="running"
        )
        db.add(execution)
        db.commit()
        
        # Map execution to user
        self.execution_user_map[execution_id] = user_id
        
        # Execute in LangFlow
        await langflow_manager.execute_flow(
            flow_id=agent.langflow_id,
            input_data=input_data,
            execution_id=execution_id
        )
        
        return execution_id
    
    async def handle_langflow_message(self, message: dict):
        """Handle message from LangFlow"""
        execution_id = message.get("execution_id")
        
        if not execution_id:
            return
        
        # Get user for this execution
        user_id = self.execution_user_map.get(execution_id)
        
        if not user_id or user_id not in self.user_connections:
            return
        
        # Get message type
        msg_type = message.get("type")
        
        if msg_type == "progress":
            # Stream progress to user
            await self.user_connections[user_id].send_json({
                "type": "agent_progress",
                "execution_id": execution_id,
                "data": message.get("data")
            })
        
        elif msg_type == "result":
            # Send final result
            await self.user_connections[user_id].send_json({
                "type": "agent_result",
                "execution_id": execution_id,
                "result": message.get("result")
            })
            
            # Update execution record
            execution = db.query(AgentExecution).filter(
                AgentExecution.execution_id == execution_id
            ).first()
            
            execution.output_data = message.get("result")
            execution.completed_at = datetime.utcnow()
            execution.status = "completed"
            db.commit()
            
            # Clean up
            del self.execution_user_map[execution_id]
        
        elif msg_type == "error":
            # Send error to user
            await self.user_connections[user_id].send_json({
                "type": "agent_error",
                "execution_id": execution_id,
                "error": message.get("error")
            })
            
            # Update execution record
            execution = db.query(AgentExecution).filter(
                AgentExecution.execution_id == execution_id
            ).first()
            
            execution.status = "failed"
            execution.error = message.get("error")
            execution.completed_at = datetime.utcnow()
            db.commit()
            
            # Clean up
            del self.execution_user_map[execution_id]

# Global bridge
ws_bridge = WebSocketBridge()
```

---

## 23.4 Agent Execution Flow

### Complete Flow

```python
@app.websocket("/ws/agent/{agent_id}")
async def agent_execution_websocket(
    websocket: WebSocket,
    agent_id: str,
    token: str = Query(...)
):
    """WebSocket endpoint for agent execution"""
    
    # Authenticate
    try:
        payload = verify_token(token)
        user_id = payload["sub"]
        tenant_id = payload["tenant_id"]
    except Exception:
        await websocket.close(code=1008)
        return
    
    # Get agent
    agent = db.query(Agent).filter(
        Agent.agent_id == agent_id,
        Agent.tenant_id == tenant_id  # Tenant isolation
    ).first()
    
    if not agent:
        await websocket.close(code=1008)
        return
    
    # Check permissions
    if not can_execute_agent(user_id, agent):
        await websocket.close(code=1008)
        return
    
    # Connect user
    await ws_bridge.connect_user(user_id, websocket)
    
    try:
        while True:
            # Receive execution request from user
            message = await websocket.receive_json()
            
            if message["type"] == "execute":
                # Execute agent
                execution_id = await ws_bridge.execute_agent(
                    agent=agent,
                    input_data=message["input"],
                    user_id=user_id
                )
                
                # Confirm execution started
                await websocket.send_json({
                    "type": "execution_started",
                    "execution_id": execution_id
                })
    
    except WebSocketDisconnect:
        ws_bridge.disconnect_user(user_id)

# Start LangFlow listener on startup
@app.on_event("startup")
async def startup():
    """Connect to LangFlow and start listening"""
    await langflow_manager.connect()
    
    # Start listener in background
    asyncio.create_task(
        langflow_manager.listen(ws_bridge.handle_langflow_message)
    )
```

### Example Client Usage

```javascript
// Frontend: Connect to agent WebSocket
const ws = new WebSocket(`ws://localhost:5000/ws/agent/${agentId}?token=${token}`);

ws.onopen = () => {
  console.log('Connected to agent');
  
  // Execute agent
  ws.send(JSON.stringify({
    type: 'execute',
    input: {
      message: 'Hello, AI agent!'
    }
  }));
};

ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  
  if (message.type === 'execution_started') {
    console.log('Execution started:', message.execution_id);
  }
  else if (message.type === 'agent_progress') {
    console.log('Progress:', message.data);
    // Update UI with progress
  }
  else if (message.type === 'agent_result') {
    console.log('Result:', message.result);
    // Display final result
  }
  else if (message.type === 'agent_error') {
    console.error('Error:', message.error);
    // Show error to user
  }
};
```

---

## 23.5 Real-Time Updates

### Streaming Progress

```python
# LangFlow sends progress updates
{
  "type": "progress",
  "execution_id": "exec-123",
  "data": {
    "step": "Calling OpenAI",
    "progress": 50,
    "details": "Processing prompt..."
  }
}

# PHTN relays to user
{
  "type": "agent_progress",
  "execution_id": "exec-123",
  "data": {
    "step": "Calling OpenAI",
    "progress": 50,
    "details": "Processing prompt..."
  }
}
```

### Token Streaming

```python
# LangFlow streams tokens as they're generated
{
  "type": "token",
  "execution_id": "exec-123",
  "token": "Hello"
}

{
  "type": "token",
  "execution_id": "exec-123",
  "token": " world"
}

# PHTN relays each token to user in real-time
```

---

## 23.6 Error Handling

### Error Types

```python
class LangFlowError(Exception):
    """Base LangFlow error"""
    pass

class LangFlowConnectionError(LangFlowError):
    """Connection to LangFlow failed"""
    pass

class LangFlowExecutionError(LangFlowError):
    """Flow execution failed"""
    pass

class LangFlowTimeoutError(LangFlowError):
    """Execution timeout"""
    pass

# Error handler
async def handle_execution_error(
    execution_id: str,
    error: Exception
):
    """Handle execution error"""
    
    # Update execution record
    execution = db.query(AgentExecution).filter(
        AgentExecution.execution_id == execution_id
    ).first()
    
    execution.status = "failed"
    execution.error = str(error)
    execution.completed_at = datetime.utcnow()
    db.commit()
    
    # Notify user via WebSocket
    user_id = ws_bridge.execution_user_map.get(execution_id)
    
    if user_id and user_id in ws_bridge.user_connections:
        await ws_bridge.user_connections[user_id].send_json({
            "type": "agent_error",
            "execution_id": execution_id,
            "error": {
                "message": str(error),
                "type": type(error).__name__
            }
        })
```

---

## 23.7 LangFlow API Integration

### HTTP API Calls

```python
import httpx

class LangFlowClient:
    """HTTP client for LangFlow API"""
    
    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url
        self.api_key = api_key
        self.client = httpx.AsyncClient()
    
    async def create_flow(self, flow_data: dict) -> str:
        """Create flow in LangFlow"""
        response = await self.client.post(
            f"{self.base_url}/api/v1/flows",
            json=flow_data,
            headers={"Authorization": f"Bearer {self.api_key}"}
        )
        
        response.raise_for_status()
        return response.json()["flow_id"]
    
    async def get_flow(self, flow_id: str) -> dict:
        """Get flow details"""
        response = await self.client.get(
            f"{self.base_url}/api/v1/flows/{flow_id}",
            headers={"Authorization": f"Bearer {self.api_key}"}
        )
        
        response.raise_for_status()
        return response.json()
    
    async def update_flow(self, flow_id: str, flow_data: dict):
        """Update flow"""
        response = await self.client.put(
            f"{self.base_url}/api/v1/flows/{flow_id}",
            json=flow_data,
            headers={"Authorization": f"Bearer {self.api_key}"}
        )
        
        response.raise_for_status()
    
    async def delete_flow(self, flow_id: str):
        """Delete flow"""
        response = await self.client.delete(
            f"{self.base_url}/api/v1/flows/{flow_id}",
            headers={"Authorization": f"Bearer {self.api_key}"}
        )
        
        response.raise_for_status()

# Usage
langflow_client = LangFlowClient(LANGFLOW_URL, LANGFLOW_API_KEY)
```

---

## 23.8 Complete Implementation

### Agent Service

```python
class AgentService:
    """Complete agent service with LangFlow integration"""
    
    def __init__(
        self,
        db: AsyncSession,
        langflow_client: LangFlowClient,
        context: HierarchyContext
    ):
        self.db = db
        self.langflow = langflow_client
        self.context = context
    
    async def create_agent(
        self,
        project_id: str,
        name: str,
        flow_data: dict
    ) -> Agent:
        """Create agent with LangFlow flow"""
        
        # Create flow in LangFlow
        langflow_id = await self.langflow.create_flow(flow_data)
        
        # Create agent in PHTN
        agent = Agent(
            agent_id=str(uuid.uuid4()),
            project_id=project_id,
            user_id=self.context.user_id,
            tenant_id=self.context.tenant_id,
            name=name,
            agent_type="langflow",
            langflow_id=langflow_id,
            configuration=flow_data,
            is_active=True,
            version="1.0"
        )
        
        self.db.add(agent)
        await self.db.commit()
        await self.db.refresh(agent)
        
        return agent
    
    async def execute_agent(
        self,
        agent_id: str,
        input_data: dict
    ) -> str:
        """Execute agent (returns execution_id for tracking)"""
        
        # Get agent
        result = await self.db.execute(
            select(Agent).where(
                Agent.agent_id == agent_id,
                Agent.tenant_id == self.context.tenant_id
            )
        )
        agent = result.scalar_one_or_none()
        
        if not agent:
            raise ValueError("Agent not found")
        
        # Execute via WebSocket bridge
        execution_id = await ws_bridge.execute_agent(
            agent=agent,
            input_data=input_data,
            user_id=self.context.user_id
        )
        
        return execution_id
    
    async def get_execution_history(
        self,
        agent_id: str,
        limit: int = 10
    ) -> List[AgentExecution]:
        """Get agent execution history"""
        
        result = await self.db.execute(
            select(AgentExecution)
            .where(AgentExecution.agent_id == agent_id)
            .order_by(AgentExecution.started_at.desc())
            .limit(limit)
        )
        
        return result.scalars().all()
```

---

## 23.9 Hands-On Projects

### Project 23.1: WebSocket Bridge
Build complete PHTN-LangFlow WebSocket bridge.

### Project 23.2: Agent Execution
Implement agent execution with streaming.

### Project 23.3: Error Handling
Add comprehensive error handling.

### Project 23.4: Execution History
Build execution history and analytics.

---

## 23.10 Key Takeaways

✅ **LangFlow = Visual AI workflow builder**  
✅ **PHTN manages auth, LangFlow executes**  
✅ **WebSocket bridge for real-time communication**  
✅ **Bidirectional streaming (progress + results)**  
✅ **Tenant isolation in PHTN, flow isolation in LangFlow**  
✅ **HTTP API for flow management**  
✅ **WebSocket for execution**  
✅ **Complete execution history stored in PHTN**  

---

## What's Next?

In **Chapter 24: Ontological Intelligence**, you'll learn:
- What is ontology
- Knowledge graphs
- Semantic relationships
- PHTN's ontological layer
- Intelligent routing

**Continue to:** `book/chapters/24_ontological_intelligence.md`

---

**End of Chapter 23**

Total Pages: ~50
