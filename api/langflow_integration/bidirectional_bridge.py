"""
LangFlow Bidirectional Bridge
Handles real-time communication between PHTN agents and LangFlow workflows.
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import JSONResponse
import asyncio
import json
import logging
from typing import Dict, Set, Optional, Any
from datetime import datetime
import uuid
from pydantic import BaseModel

# Import your existing telemetry
from utils.telemetry import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/v1/langflow", tags=["LangFlow Integration"])

class LangFlowBridge:
    """Main bridge for LangFlow bidirectional communication"""
    
    def __init__(self):
        # Connection pools
        self.langflow_connections: Set[WebSocket] = set()
        self.phtn_frontend_connections: Set[WebSocket] = set()
        
        # Agent-workflow mapping
        self.agent_workflows: Dict[str, str] = {}  # agent_id -> workflow_id
        self.workflow_agents: Dict[str, Set[str]] = {}  # workflow_id -> set of agent_ids
        
        # Live execution tracking
        self.active_executions: Dict[str, dict] = {}  # agent_id -> execution_state
        
        # Connection metadata
        self.connection_metadata: Dict[str, dict] = {}
        
        logger.info("🔄 LangFlow Bidirectional Bridge initialized")
    
    async def connect_langflow(self, websocket: WebSocket, workflow_id: str = None):
        """Connect LangFlow instance"""
        await websocket.accept()
        self.langflow_connections.add(websocket)
        
        # Store connection metadata
        connection_id = str(uuid.uuid4())
        self.connection_metadata[connection_id] = {
            "type": "langflow",
            "workflow_id": workflow_id,
            "connected_at": datetime.now().isoformat(),
            "websocket": websocket
        }
        
        logger.info(f"🔗 LangFlow connected: workflow_id={workflow_id}, connection_id={connection_id}")
        
        # Send initial state
        await self.send_to_langflow(websocket, {
            "type": "connection_established",
            "connection_id": connection_id,
            "message": "Connected to PHTN Bridge",
            "active_agents": list(self.active_executions.keys()),
            "bridge_status": {
                "total_connections": len(self.langflow_connections) + len(self.phtn_frontend_connections),
                "langflow_connections": len(self.langflow_connections),
                "phtn_connections": len(self.phtn_frontend_connections)
            }
        })
    
    async def connect_phtn_frontend(self, websocket: WebSocket, user_id: str = None):
        """Connect PHTN frontend"""
        await websocket.accept()
        self.phtn_frontend_connections.add(websocket)
        
        connection_id = str(uuid.uuid4())
        self.connection_metadata[connection_id] = {
            "type": "phtn_frontend",
            "user_id": user_id,
            "connected_at": datetime.now().isoformat(),
            "websocket": websocket
        }
        
        logger.info(f"🔗 PHTN Frontend connected: user_id={user_id}, connection_id={connection_id}")
        
        # Send current state
        await self.send_to_phtn_frontend(websocket, {
            "type": "bridge_status",
            "connection_id": connection_id,
            "langflow_connected": len(self.langflow_connections) > 0,
            "active_agents": len(self.active_executions),
            "active_workflows": len(self.workflow_agents),
            "bridge_health": "healthy"
        })
    
    async def handle_langflow_message(self, websocket: WebSocket, message: dict):
        """Handle messages from LangFlow"""
        msg_type = message.get("type")
        
        logger.info(f"📨 LangFlow message: {msg_type}", extra={
            "message_type": msg_type,
            "message_size": len(str(message)),
            "timestamp": datetime.now().isoformat()
        })
        
        try:
            if msg_type == "workflow_modified":
                await self.handle_workflow_modification(message)
            elif msg_type == "node_execution_request":
                await self.handle_node_execution_request(message)
            elif msg_type == "workflow_export":
                await self.handle_workflow_export(message)
            elif msg_type == "template_request":
                await self.handle_template_request(message)
            elif msg_type == "ping":
                await self.send_to_langflow(websocket, {"type": "pong", "timestamp": datetime.now().isoformat()})
            else:
                logger.warning(f"Unknown LangFlow message type: {msg_type}")
                await self.send_to_langflow(websocket, {
                    "type": "error",
                    "message": f"Unknown message type: {msg_type}"
                })
        except Exception as e:
            logger.error(f"Error handling LangFlow message: {e}", exc_info=True)
            await self.send_to_langflow(websocket, {
                "type": "error",
                "message": f"Error processing message: {str(e)}"
            })
    
    async def handle_phtn_message(self, websocket: WebSocket, message: dict):
        """Handle messages from PHTN frontend"""
        msg_type = message.get("type")
        
        logger.info(f"📨 PHTN message: {msg_type}", extra={
            "message_type": msg_type,
            "message_size": len(str(message)),
            "timestamp": datetime.now().isoformat()
        })
        
        try:
            if msg_type == "agent_execution_update":
                await self.handle_agent_execution_update(message)
            elif msg_type == "agent_created":
                await self.handle_agent_created(message)
            elif msg_type == "request_workflow_sync":
                await self.handle_workflow_sync_request(message)
            elif msg_type == "ping":
                await self.send_to_phtn_frontend(websocket, {"type": "pong", "timestamp": datetime.now().isoformat()})
            else:
                logger.warning(f"Unknown PHTN message type: {msg_type}")
                await self.send_to_phtn_frontend(websocket, {
                    "type": "error",
                    "message": f"Unknown message type: {msg_type}"
                })
        except Exception as e:
            logger.error(f"Error handling PHTN message: {e}", exc_info=True)
            await self.send_to_phtn_frontend(websocket, {
                "type": "error",
                "message": f"Error processing message: {str(e)}"
            })
    
    async def handle_workflow_modification(self, message: dict):
        """Handle workflow modifications from LangFlow"""
        workflow_id = message.get("workflow_id")
        modification = message.get("modification")
        
        if not workflow_id or not modification:
            logger.error("Invalid workflow modification message - missing workflow_id or modification")
            return
        
        # Find affected agents
        affected_agents = self.workflow_agents.get(workflow_id, set())
        
        logger.info(f"🔄 Workflow {workflow_id} modified, affecting {len(affected_agents)} agents")
        
        # Apply modifications to running agents
        modification_results = []
        for agent_id in affected_agents:
            try:
                result = await self.apply_hot_modification(agent_id, modification)
                modification_results.append({
                    "agent_id": agent_id,
                    "status": "success",
                    "result": result
                })
            except Exception as e:
                logger.error(f"Failed to apply modification to agent {agent_id}: {e}")
                modification_results.append({
                    "agent_id": agent_id,
                    "status": "error",
                    "error": str(e)
                })
        
        # Notify PHTN frontend
        await self.broadcast_to_phtn_frontend({
            "type": "workflow_modified",
            "workflow_id": workflow_id,
            "affected_agents": list(affected_agents),
            "modification": modification,
            "modification_results": modification_results,
            "timestamp": datetime.now().isoformat()
        })
    
    async def handle_node_execution_request(self, message: dict):
        """Handle node execution requests from LangFlow"""
        node_id = message.get("node_id")
        workflow_id = message.get("workflow_id")
        execution_data = message.get("execution_data", {})
        
        logger.info(f"🎯 Node execution request: {node_id} in workflow {workflow_id}")
        
        # Find agents using this workflow
        affected_agents = self.workflow_agents.get(workflow_id, set())
        
        # Notify PHTN frontend about node execution
        await self.broadcast_to_phtn_frontend({
            "type": "node_execution_request",
            "node_id": node_id,
            "workflow_id": workflow_id,
            "affected_agents": list(affected_agents),
            "execution_data": execution_data,
            "timestamp": datetime.now().isoformat()
        })
    
    async def handle_workflow_export(self, message: dict):
        """Handle workflow export requests from LangFlow"""
        workflow_id = message.get("workflow_id")
        workflow_data = message.get("workflow_data", {})
        
        logger.info(f"📤 Workflow export request: {workflow_id}")
        
        # Process workflow export
        from .workflow_sync import workflow_sync_manager
        
        try:
            agent_spec = await workflow_sync_manager.import_workflow_to_agent(workflow_data)
            
            # Notify PHTN frontend
            await self.broadcast_to_phtn_frontend({
                "type": "workflow_exported",
                "workflow_id": workflow_id,
                "agent_specification": agent_spec,
                "timestamp": datetime.now().isoformat()
            })
            
        except Exception as e:
            logger.error(f"Failed to export workflow {workflow_id}: {e}")
    
    async def handle_template_request(self, message: dict):
        """Handle template requests from LangFlow"""
        template_type = message.get("template_type")
        agent_type = message.get("agent_type", "general")
        
        logger.info(f"📋 Template request: {template_type} for {agent_type}")
        
        # Generate template based on agent type
        template = await self.generate_workflow_template(agent_type)
        
        # Send template back to LangFlow
        await self.broadcast_to_langflow({
            "type": "template_response",
            "template_type": template_type,
            "agent_type": agent_type,
            "template": template,
            "timestamp": datetime.now().isoformat()
        })
    
    async def handle_workflow_sync_request(self, message: dict):
        """Handle workflow sync requests from PHTN frontend"""
        agent_id = message.get("agent_id")
        sync_type = message.get("sync_type", "full")
        
        logger.info(f"🔄 Workflow sync request for agent {agent_id}: {sync_type}")
        
        # Get workflow ID for this agent
        workflow_id = self.agent_workflows.get(agent_id)
        
        if workflow_id:
            # Send sync request to LangFlow
            await self.broadcast_to_langflow({
                "type": "sync_request",
                "agent_id": agent_id,
                "workflow_id": workflow_id,
                "sync_type": sync_type,
                "timestamp": datetime.now().isoformat()
            })
    
    async def handle_agent_execution_update(self, message: dict):
        """Handle agent execution updates from PHTN"""
        agent_id = message.get("agent_id")
        execution_state = message.get("execution_state")
        
        if not agent_id or not execution_state:
            logger.error("Invalid agent execution update - missing agent_id or execution_state")
            return
        
        # Update active executions
        self.active_executions[agent_id] = {
            **execution_state,
            "last_updated": datetime.now().isoformat()
        }
        
        # Get workflow ID for this agent
        workflow_id = self.agent_workflows.get(agent_id)
        
        if workflow_id:
            # Send execution state to LangFlow for visualization
            await self.broadcast_to_langflow({
                "type": "agent_execution_update",
                "agent_id": agent_id,
                "workflow_id": workflow_id,
                "current_node": execution_state.get("current_node"),
                "status": execution_state.get("status"),
                "output": execution_state.get("output"),
                "progress": execution_state.get("progress", 0),
                "timestamp": execution_state.get("timestamp", datetime.now().isoformat())
            })
    
    async def handle_agent_created(self, message: dict):
        """Handle new agent creation from PHTN"""
        agent_id = message.get("agent_id")
        agent_spec = message.get("agent_specification", {})
        
        if not agent_id:
            logger.error("Invalid agent created message - missing agent_id")
            return
        
        logger.info(f"🤖 New agent created: {agent_id}")
        
        # Notify LangFlow about new agent
        await self.broadcast_to_langflow({
            "type": "agent_created",
            "agent_id": agent_id,
            "agent_specification": agent_spec,
            "available_for_workflow": True,
            "timestamp": datetime.now().isoformat()
        })
    
    async def apply_hot_modification(self, agent_id: str, modification: dict):
        """Apply hot modification to running agent"""
        try:
            # Import your hot modification service
            from api.services.hot_modification.agent_modifier import HotAgentModifier
            
            modifier = HotAgentModifier()
            result = await modifier.modify_agent(agent_id, modification)
            
            logger.info(f"✅ Hot modification applied to agent {agent_id}: {result}")
            
            # Notify success
            await self.broadcast_to_phtn_frontend({
                "type": "hot_modification_applied",
                "agent_id": agent_id,
                "modification": modification,
                "result": result,
                "timestamp": datetime.now().isoformat()
            })
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Hot modification failed for agent {agent_id}: {e}")
            
            await self.broadcast_to_phtn_frontend({
                "type": "hot_modification_failed",
                "agent_id": agent_id,
                "modification": modification,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            })
            
            raise e
    
    async def generate_workflow_template(self, agent_type: str) -> dict:
        """Generate workflow template for specific agent type"""
        
        templates = {
            "qa_agent": {
                "name": "QA Agent Workflow",
                "description": "Quality Assurance testing workflow",
                "nodes": [
                    {"id": "input", "type": "InputNode", "label": "Test Requirements"},
                    {"id": "analyze", "type": "ProcessingNode", "label": "Analyze Requirements"},
                    {"id": "test", "type": "ProcessingNode", "label": "Execute Tests"},
                    {"id": "report", "type": "OutputNode", "label": "Generate Report"}
                ]
            },
            "code_agent": {
                "name": "Code Agent Workflow",
                "description": "Software development workflow",
                "nodes": [
                    {"id": "input", "type": "InputNode", "label": "Code Requirements"},
                    {"id": "design", "type": "ProcessingNode", "label": "Design Solution"},
                    {"id": "implement", "type": "ProcessingNode", "label": "Write Code"},
                    {"id": "test", "type": "ProcessingNode", "label": "Test Code"},
                    {"id": "output", "type": "OutputNode", "label": "Deliver Code"}
                ]
            },
            "general": {
                "name": "General Agent Workflow",
                "description": "General purpose agent workflow",
                "nodes": [
                    {"id": "input", "type": "InputNode", "label": "Input"},
                    {"id": "process", "type": "ProcessingNode", "label": "Process"},
                    {"id": "output", "type": "OutputNode", "label": "Output"}
                ]
            }
        }
        
        return templates.get(agent_type, templates["general"])
    
    async def register_agent_workflow(self, agent_id: str, workflow_id: str):
        """Register agent-workflow relationship"""
        self.agent_workflows[agent_id] = workflow_id
        
        if workflow_id not in self.workflow_agents:
            self.workflow_agents[workflow_id] = set()
        self.workflow_agents[workflow_id].add(agent_id)
        
        logger.info(f"🔗 Registered agent {agent_id} with workflow {workflow_id}")
        
        # Notify both sides of the registration
        await self.broadcast_to_langflow({
            "type": "agent_workflow_registered",
            "agent_id": agent_id,
            "workflow_id": workflow_id,
            "timestamp": datetime.now().isoformat()
        })
        
        await self.broadcast_to_phtn_frontend({
            "type": "agent_workflow_registered",
            "agent_id": agent_id,
            "workflow_id": workflow_id,
            "timestamp": datetime.now().isoformat()
        })
    
    async def send_to_langflow(self, websocket: WebSocket, message: dict):
        """Send message to specific LangFlow connection"""
        try:
            await websocket.send_text(json.dumps(message))
        except Exception as e:
            logger.error(f"❌ Failed to send to LangFlow: {e}")
            self.langflow_connections.discard(websocket)
            # Clean up connection metadata
            self._cleanup_connection_metadata(websocket)
    
    async def send_to_phtn_frontend(self, websocket: WebSocket, message: dict):
        """Send message to specific PHTN frontend connection"""
        try:
            await websocket.send_text(json.dumps(message))
        except Exception as e:
            logger.error(f"❌ Failed to send to PHTN frontend: {e}")
            self.phtn_frontend_connections.discard(websocket)
            self._cleanup_connection_metadata(websocket)
    
    async def broadcast_to_langflow(self, message: dict):
        """Broadcast message to all LangFlow connections"""
        if not self.langflow_connections:
            logger.debug("No LangFlow connections to broadcast to")
            return
            
        disconnected = []
        for websocket in self.langflow_connections:
            try:
                await websocket.send_text(json.dumps(message))
            except:
                disconnected.append(websocket)
        
        # Clean up disconnected connections
        for ws in disconnected:
            self.langflow_connections.discard(ws)
            self._cleanup_connection_metadata(ws)
    
    async def broadcast_to_phtn_frontend(self, message: dict):
        """Broadcast message to all PHTN frontend connections"""
        if not self.phtn_frontend_connections:
            logger.debug("No PHTN frontend connections to broadcast to")
            return
            
        disconnected = []
        for websocket in self.phtn_frontend_connections:
            try:
                await websocket.send_text(json.dumps(message))
            except:
                disconnected.append(websocket)
        
        for ws in disconnected:
            self.phtn_frontend_connections.discard(ws)
            self._cleanup_connection_metadata(ws)
    
    def _cleanup_connection_metadata(self, websocket: WebSocket):
        """Clean up connection metadata for disconnected websocket"""
        to_remove = []
        for conn_id, metadata in self.connection_metadata.items():
            if metadata.get("websocket") == websocket:
                to_remove.append(conn_id)
        
        for conn_id in to_remove:
            del self.connection_metadata[conn_id]
    
    def disconnect_langflow(self, websocket: WebSocket):
        """Handle LangFlow disconnection"""
        self.langflow_connections.discard(websocket)
        self._cleanup_connection_metadata(websocket)
        logger.info("🔌 LangFlow disconnected")
    
    def disconnect_phtn_frontend(self, websocket: WebSocket):
        """Handle PHTN frontend disconnection"""
        self.phtn_frontend_connections.discard(websocket)
        self._cleanup_connection_metadata(websocket)
        logger.info("🔌 PHTN frontend disconnected")
    
    def get_bridge_status(self) -> dict:
        """Get comprehensive bridge status"""
        return {
            "bridge_health": "healthy",
            "connections": {
                "langflow_connections": len(self.langflow_connections),
                "phtn_connections": len(self.phtn_frontend_connections),
                "total_connections": len(self.langflow_connections) + len(self.phtn_frontend_connections)
            },
            "agents": {
                "active_agents": len(self.active_executions),
                "registered_workflows": len(self.workflow_agents),
                "agent_workflow_mappings": len(self.agent_workflows)
            },
            "uptime": datetime.now().isoformat(),
            "version": "1.0.0"
        }

# Global bridge instance
bridge = LangFlowBridge()

# Pydantic models for API endpoints
class AgentWorkflowRegistration(BaseModel):
    agent_id: str
    workflow_id: str

class BridgeStatusResponse(BaseModel):
    bridge_health: str
    connections: dict
    agents: dict
    uptime: str
    version: str

# API Endpoints
@router.post("/register-agent-workflow", summary="Register Agent-Workflow Relationship")
async def register_agent_workflow(registration: AgentWorkflowRegistration):
    """Register agent-workflow relationship for bidirectional sync"""
    try:
        await bridge.register_agent_workflow(registration.agent_id, registration.workflow_id)
        return {
            "status": "success", 
            "message": f"Agent {registration.agent_id} registered with workflow {registration.workflow_id}",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Failed to register agent-workflow: {e}")
        raise HTTPException(status_code=500, detail=f"Registration failed: {str(e)}")

@router.get("/bridge-status", response_model=BridgeStatusResponse, summary="Get Bridge Status")
async def get_bridge_status():
    """Get bidirectional bridge status"""
    return bridge.get_bridge_status()

@router.get("/active-agents", summary="Get Active Agents")
async def get_active_agents():
    """Get list of active agents with their execution states"""
    return {
        "active_agents": bridge.active_executions,
        "count": len(bridge.active_executions),
        "timestamp": datetime.now().isoformat()
    }

@router.get("/workflow-mappings", summary="Get Workflow Mappings")
async def get_workflow_mappings():
    """Get agent-workflow mappings"""
    return {
        "agent_workflows": bridge.agent_workflows,
        "workflow_agents": {k: list(v) for k, v in bridge.workflow_agents.items()},
        "timestamp": datetime.now().isoformat()
    }

@router.post("/test-connection", summary="Test Bridge Connection")
async def test_bridge_connection():
    """Test the bridge connection and functionality"""
    return {
        "status": "success",
        "message": "LangFlow bridge is operational",
        "bridge_status": bridge.get_bridge_status(),
        "timestamp": datetime.now().isoformat()
    }
