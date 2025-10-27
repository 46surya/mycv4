"""
WebSocket Bridge for LangFlow Integration
Handles WebSocket connections and routing for LangFlow bidirectional communication.
"""

from fastapi import WebSocket, WebSocketDisconnect
import json
import asyncio
from typing import Dict, Set
from datetime import datetime

from utils.telemetry import get_logger
from api.langflow_integration.bidirectional_bridge import bridge

logger = get_logger(__name__)

class WebSocketManager:
    """Manages WebSocket connections for LangFlow integration"""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.connection_types: Dict[str, str] = {}  # connection_id -> type (langflow/phtn)
        
        logger.info("🔌 WebSocket Manager initialized")
    
    async def connect_langflow(self, websocket: WebSocket, workflow_id: str, connection_id: str = None):
        """Handle LangFlow WebSocket connection"""
        if connection_id is None:
            connection_id = f"langflow_{workflow_id}_{datetime.now().timestamp()}"
        
        await bridge.connect_langflow(websocket, workflow_id)
        
        self.active_connections[connection_id] = websocket
        self.connection_types[connection_id] = "langflow"
        
        logger.info(f"LangFlow WebSocket connected: {connection_id}")
        
        try:
            while True:
                data = await websocket.receive_text()
                message = json.loads(data)
                await bridge.handle_langflow_message(websocket, message)
        except WebSocketDisconnect:
            await self.disconnect_langflow(websocket, connection_id)
        except Exception as e:
            logger.error(f"LangFlow WebSocket error: {e}")
            await self.disconnect_langflow(websocket, connection_id)
    
    async def connect_phtn_frontend(self, websocket: WebSocket, user_id: str, connection_id: str = None):
        """Handle PHTN frontend WebSocket connection"""
        if connection_id is None:
            connection_id = f"phtn_{user_id}_{datetime.now().timestamp()}"
        
        await bridge.connect_phtn_frontend(websocket, user_id)
        
        self.active_connections[connection_id] = websocket
        self.connection_types[connection_id] = "phtn"
        
        logger.info(f"PHTN frontend WebSocket connected: {connection_id}")
        
        try:
            while True:
                data = await websocket.receive_text()
                message = json.loads(data)
                await bridge.handle_phtn_message(websocket, message)
        except WebSocketDisconnect:
            await self.disconnect_phtn_frontend(websocket, connection_id)
        except Exception as e:
            logger.error(f"PHTN frontend WebSocket error: {e}")
            await self.disconnect_phtn_frontend(websocket, connection_id)
    
    async def disconnect_langflow(self, websocket: WebSocket, connection_id: str):
        """Handle LangFlow disconnection"""
        bridge.disconnect_langflow(websocket)
        
        if connection_id in self.active_connections:
            del self.active_connections[connection_id]
        if connection_id in self.connection_types:
            del self.connection_types[connection_id]
        
        logger.info(f"LangFlow WebSocket disconnected: {connection_id}")
    
    async def disconnect_phtn_frontend(self, websocket: WebSocket, connection_id: str):
        """Handle PHTN frontend disconnection"""
        bridge.disconnect_phtn_frontend(websocket)
        
        if connection_id in self.active_connections:
            del self.active_connections[connection_id]
        if connection_id in self.connection_types:
            del self.connection_types[connection_id]
        
        logger.info(f"PHTN frontend WebSocket disconnected: {connection_id}")
    
    def get_connection_stats(self) -> dict:
        """Get WebSocket connection statistics"""
        langflow_connections = len([t for t in self.connection_types.values() if t == "langflow"])
        phtn_connections = len([t for t in self.connection_types.values() if t == "phtn"])
        
        return {
            "total_connections": len(self.active_connections),
            "langflow_connections": langflow_connections,
            "phtn_connections": phtn_connections,
            "connection_details": {
                conn_id: conn_type 
                for conn_id, conn_type in self.connection_types.items()
            }
        }

# Global WebSocket manager instance
websocket_manager = WebSocketManager()

