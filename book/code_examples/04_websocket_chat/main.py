"""
Real-Time WebSocket Chat Application
From Chapter 19: WebSocket Architecture

Demonstrates WebSocket connections, broadcasting, and connection management.
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from typing import Dict, Set
import json
import uuid
from datetime import datetime

app = FastAPI(title="WebSocket Chat")

# Connection manager
class ConnectionManager:
    def __init__(self):
        # room_id -> set of WebSocket connections
        self.active_connections: Dict[str, Set[WebSocket]] = {}
        # websocket -> user info
        self.user_info: Dict[WebSocket, dict] = {}
    
    async def connect(self, websocket: WebSocket, room_id: str, username: str):
        """Accept WebSocket connection and add to room"""
        await websocket.accept()
        
        # Create room if doesn't exist
        if room_id not in self.active_connections:
            self.active_connections[room_id] = set()
        
        # Add connection
        self.active_connections[room_id].add(websocket)
        self.user_info[websocket] = {
            "username": username,
            "room_id": room_id,
            "user_id": str(uuid.uuid4())
        }
        
        # Notify room
        await self.broadcast_to_room(
            room_id,
            {
                "type": "user_joined",
                "username": username,
                "timestamp": datetime.utcnow().isoformat()
            }
        )
    
    def disconnect(self, websocket: WebSocket):
        """Remove WebSocket connection"""
        if websocket in self.user_info:
            user = self.user_info[websocket]
            room_id = user["room_id"]
            
            # Remove from room
            if room_id in self.active_connections:
                self.active_connections[room_id].discard(websocket)
                
                # Clean up empty rooms
                if not self.active_connections[room_id]:
                    del self.active_connections[room_id]
            
            # Remove user info
            del self.user_info[websocket]
            
            return user
        return None
    
    async def broadcast_to_room(self, room_id: str, message: dict):
        """Send message to all connections in a room"""
        if room_id in self.active_connections:
            # Send to all connections in parallel
            for connection in self.active_connections[room_id]:
                try:
                    await connection.send_json(message)
                except:
                    pass  # Connection might be dead
    
    async def send_personal_message(self, websocket: WebSocket, message: dict):
        """Send message to specific connection"""
        await websocket.send_json(message)
    
    def get_room_users(self, room_id: str) -> list:
        """Get list of users in a room"""
        if room_id not in self.active_connections:
            return []
        
        return [
            self.user_info[ws]["username"]
            for ws in self.active_connections[room_id]
            if ws in self.user_info
        ]


manager = ConnectionManager()


@app.websocket("/ws/{room_id}")
async def websocket_endpoint(websocket: WebSocket, room_id: str, username: str = "Anonymous"):
    """WebSocket endpoint for chat rooms"""
    await manager.connect(websocket, room_id, username)
    
    try:
        while True:
            # Receive message
            data = await websocket.receive_text()
            
            try:
                message_data = json.loads(data)
            except json.JSONDecodeError:
                # If not JSON, treat as plain text
                message_data = {"type": "message", "content": data}
            
            # Handle different message types
            message_type = message_data.get("type", "message")
            
            if message_type == "message":
                # Broadcast chat message
                user = manager.user_info[websocket]
                await manager.broadcast_to_room(
                    room_id,
                    {
                        "type": "message",
                        "username": user["username"],
                        "user_id": user["user_id"],
                        "content": message_data.get("content", ""),
                        "timestamp": datetime.utcnow().isoformat()
                    }
                )
            
            elif message_type == "typing":
                # Broadcast typing indicator (don't send to self)
                user = manager.user_info[websocket]
                for connection in manager.active_connections[room_id]:
                    if connection != websocket:
                        await connection.send_json({
                            "type": "typing",
                            "username": user["username"]
                        })
            
            elif message_type == "get_users":
                # Send user list to requester
                users = manager.get_room_users(room_id)
                await manager.send_personal_message(
                    websocket,
                    {
                        "type": "user_list",
                        "users": users
                    }
                )
    
    except WebSocketDisconnect:
        # Handle disconnect
        user = manager.disconnect(websocket)
        
        if user:
            await manager.broadcast_to_room(
                room_id,
                {
                    "type": "user_left",
                    "username": user["username"],
                    "timestamp": datetime.utcnow().isoformat()
                }
            )


@app.get("/")
async def root():
    return {
        "message": "WebSocket Chat API",
        "usage": {
            "connect": "ws://localhost:8000/ws/{room_id}?username={username}",
            "send_message": '{"type": "message", "content": "Hello!"}',
            "typing": '{"type": "typing"}',
            "get_users": '{"type": "get_users"}'
        }
    }


@app.get("/rooms/{room_id}/users")
async def get_room_users(room_id: str):
    """Get list of users currently in a room"""
    users = manager.get_room_users(room_id)
    return {
        "room_id": room_id,
        "user_count": len(users),
        "users": users
    }


# Run with: uvicorn main:app --reload
