# Chapter 19: WebSocket Architecture - Real-Time Communication

**Chapter Goal:** Master WebSocket architecture for real-time features like PHTN's LangFlow integration.

**Time to Complete:** 1-2 weeks  
**Hands-On Projects:** 5  
**Exercises:** 15  

---

## Table of Contents
19.1 WebSocket Architecture  
19.2 Connection Management  
19.3 Message Patterns  
19.4 Broadcasting Strategies  
19.5 Room-Based Messaging  
19.6 Authentication & Security  
19.7 Scaling WebSockets  
19.8 PHTN's WebSocket System  
19.9 Hands-On Projects  
19.10 Key Takeaways  

---

## 19.1 WebSocket Architecture

### Connection Manager

```python
from fastapi import WebSocket
from typing import Dict, List

class ConnectionManager:
    """Manage WebSocket connections"""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, websocket: WebSocket, client_id: str):
        """Accept and store connection"""
        await websocket.accept()
        self.active_connections[client_id] = websocket
    
    def disconnect(self, client_id: str):
        """Remove connection"""
        if client_id in self.active_connections:
            del self.active_connections[client_id]
    
    async def send_personal_message(self, message: str, client_id: str):
        """Send to specific client"""
        if client_id in self.active_connections:
            websocket = self.active_connections[client_id]
            await websocket.send_text(message)
    
    async def broadcast(self, message: str):
        """Send to all connected clients"""
        for connection in self.active_connections.values():
            await connection.send_text(message)

# Global manager
manager = ConnectionManager()

@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await manager.connect(websocket, client_id)
    
    try:
        while True:
            data = await websocket.receive_text()
            await manager.broadcast(f"Client {client_id}: {data}")
    except WebSocketDisconnect:
        manager.disconnect(client_id)
        await manager.broadcast(f"Client {client_id} left")
```

---

## 19.2 Connection Management

### Connection Lifecycle

```
1. Client connects → WebSocket handshake
2. Connection accepted → Store in manager
3. Active → Send/receive messages
4. Disconnect → Clean up resources
5. Reconnect → Re-establish connection
```

### Advanced Connection Manager

```python
from datetime import datetime
from dataclasses import dataclass
import asyncio

@dataclass
class Connection:
    websocket: WebSocket
    client_id: str
    user_id: str
    connected_at: datetime
    last_heartbeat: datetime

class AdvancedConnectionManager:
    def __init__(self):
        self.connections: Dict[str, Connection] = {}
        self.user_connections: Dict[str, List[str]] = {}  # user_id -> [client_ids]
    
    async def connect(
        self,
        websocket: WebSocket,
        client_id: str,
        user_id: str
    ):
        """Connect client"""
        await websocket.accept()
        
        # Store connection
        conn = Connection(
            websocket=websocket,
            client_id=client_id,
            user_id=user_id,
            connected_at=datetime.utcnow(),
            last_heartbeat=datetime.utcnow()
        )
        self.connections[client_id] = conn
        
        # Track user connections
        if user_id not in self.user_connections:
            self.user_connections[user_id] = []
        self.user_connections[user_id].append(client_id)
    
    def disconnect(self, client_id: str):
        """Disconnect client"""
        if client_id in self.connections:
            conn = self.connections[client_id]
            
            # Remove from user connections
            if conn.user_id in self.user_connections:
                self.user_connections[conn.user_id].remove(client_id)
                if not self.user_connections[conn.user_id]:
                    del self.user_connections[conn.user_id]
            
            # Remove connection
            del self.connections[client_id]
    
    async def send_to_user(self, user_id: str, message: dict):
        """Send to all connections of a user"""
        if user_id in self.user_connections:
            for client_id in self.user_connections[user_id]:
                await self.send_json(client_id, message)
    
    async def send_json(self, client_id: str, message: dict):
        """Send JSON message"""
        if client_id in self.connections:
            await self.connections[client_id].websocket.send_json(message)
    
    async def heartbeat(self, client_id: str):
        """Update heartbeat timestamp"""
        if client_id in self.connections:
            self.connections[client_id].last_heartbeat = datetime.utcnow()
    
    async def check_stale_connections(self):
        """Clean up stale connections"""
        now = datetime.utcnow()
        stale = []
        
        for client_id, conn in self.connections.items():
            # No heartbeat in 60 seconds
            if (now - conn.last_heartbeat).seconds > 60:
                stale.append(client_id)
        
        for client_id in stale:
            await self.disconnect(client_id)
    
    def get_stats(self) -> dict:
        """Get connection statistics"""
        return {
            "total_connections": len(self.connections),
            "unique_users": len(self.user_connections),
            "connections_per_user": {
                user_id: len(client_ids)
                for user_id, client_ids in self.user_connections.items()
            }
        }
```

---

## 19.3 Message Patterns

### JSON Messages

```python
from pydantic import BaseModel
from enum import Enum

class MessageType(str, Enum):
    CHAT = "chat"
    NOTIFICATION = "notification"
    STATUS = "status"
    COMMAND = "command"

class WSMessage(BaseModel):
    type: MessageType
    data: dict
    timestamp: datetime = datetime.utcnow()

@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await manager.connect(websocket, client_id)
    
    try:
        while True:
            # Receive JSON
            message_data = await websocket.receive_json()
            message = WSMessage(**message_data)
            
            # Handle by type
            if message.type == MessageType.CHAT:
                await handle_chat_message(client_id, message.data)
            elif message.type == MessageType.COMMAND:
                await handle_command(client_id, message.data)
            
    except WebSocketDisconnect:
        manager.disconnect(client_id)
```

### Request-Response Pattern

```python
import uuid

class RequestResponseManager:
    def __init__(self):
        self.pending_requests: Dict[str, asyncio.Future] = {}
    
    async def send_request(
        self,
        websocket: WebSocket,
        command: str,
        data: dict
    ) -> dict:
        """Send request and wait for response"""
        request_id = str(uuid.uuid4())
        
        # Create future for response
        future = asyncio.Future()
        self.pending_requests[request_id] = future
        
        # Send request
        await websocket.send_json({
            "request_id": request_id,
            "command": command,
            "data": data
        })
        
        # Wait for response (with timeout)
        try:
            response = await asyncio.wait_for(future, timeout=30.0)
            return response
        finally:
            del self.pending_requests[request_id]
    
    def handle_response(self, request_id: str, response: dict):
        """Handle response from client"""
        if request_id in self.pending_requests:
            self.pending_requests[request_id].set_result(response)
```

---

## 19.4 Broadcasting Strategies

### Broadcast to All

```python
async def broadcast_to_all(message: dict):
    """Send to all connected clients"""
    for connection in manager.connections.values():
        await connection.websocket.send_json(message)
```

### Selective Broadcasting

```python
async def broadcast_to_tenant(tenant_id: str, message: dict):
    """Send to all users in tenant"""
    for conn in manager.connections.values():
        if conn.tenant_id == tenant_id:
            await conn.websocket.send_json(message)

async def broadcast_to_team(team_id: str, message: dict):
    """Send to all users in team"""
    for conn in manager.connections.values():
        if team_id in conn.team_ids:
            await conn.websocket.send_json(message)
```

### Efficient Broadcasting with Pub/Sub

```python
import redis.asyncio as redis

class PubSubManager:
    """Redis pub/sub for distributed WebSocket"""
    
    def __init__(self, redis_url: str):
        self.redis = redis.from_url(redis_url)
        self.pubsub = self.redis.pubsub()
    
    async def subscribe(self, channel: str):
        """Subscribe to channel"""
        await self.pubsub.subscribe(channel)
    
    async def publish(self, channel: str, message: dict):
        """Publish message to channel"""
        await self.redis.publish(channel, json.dumps(message))
    
    async def listen(self):
        """Listen for messages"""
        async for message in self.pubsub.listen():
            if message["type"] == "message":
                data = json.loads(message["data"])
                yield data

# Usage
pubsub = PubSubManager("redis://localhost")

async def websocket_listener():
    """Listen for Redis messages and broadcast"""
    await pubsub.subscribe("notifications")
    
    async for message in pubsub.listen():
        await manager.broadcast(message)

# Start listener on startup
@app.on_event("startup")
async def startup():
    asyncio.create_task(websocket_listener())
```

---

## 19.5 Room-Based Messaging

### Room Manager

```python
class RoomManager:
    """Manage WebSocket rooms"""
    
    def __init__(self):
        self.rooms: Dict[str, Set[str]] = {}  # room_id -> {client_ids}
    
    def join_room(self, room_id: str, client_id: str):
        """Add client to room"""
        if room_id not in self.rooms:
            self.rooms[room_id] = set()
        self.rooms[room_id].add(client_id)
    
    def leave_room(self, room_id: str, client_id: str):
        """Remove client from room"""
        if room_id in self.rooms:
            self.rooms[room_id].discard(client_id)
            if not self.rooms[room_id]:
                del self.rooms[room_id]
    
    def leave_all_rooms(self, client_id: str):
        """Remove client from all rooms"""
        for room_id in list(self.rooms.keys()):
            self.leave_room(room_id, client_id)
    
    async def send_to_room(self, room_id: str, message: dict):
        """Send message to all clients in room"""
        if room_id in self.rooms:
            for client_id in self.rooms[room_id]:
                await manager.send_json(client_id, message)
    
    def get_room_members(self, room_id: str) -> List[str]:
        """Get list of clients in room"""
        return list(self.rooms.get(room_id, set()))

room_manager = RoomManager()

@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await manager.connect(websocket, client_id)
    
    try:
        while True:
            message = await websocket.receive_json()
            
            if message["type"] == "join_room":
                room_id = message["room_id"]
                room_manager.join_room(room_id, client_id)
                await room_manager.send_to_room(room_id, {
                    "type": "user_joined",
                    "client_id": client_id
                })
            
            elif message["type"] == "leave_room":
                room_id = message["room_id"]
                room_manager.leave_room(room_id, client_id)
            
            elif message["type"] == "room_message":
                room_id = message["room_id"]
                await room_manager.send_to_room(room_id, {
                    "type": "message",
                    "from": client_id,
                    "content": message["content"]
                })
    
    except WebSocketDisconnect:
        room_manager.leave_all_rooms(client_id)
        manager.disconnect(client_id)
```

---

## 19.6 Authentication & Security

### Token-Based Auth

```python
@app.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: str = Query(...)
):
    # Verify token
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        user_id = payload["sub"]
    except jwt.JWTError:
        await websocket.close(code=1008)  # Policy violation
        return
    
    # Connect
    client_id = str(uuid.uuid4())
    await manager.connect(websocket, client_id, user_id)
    
    # Handle messages
    try:
        while True:
            data = await websocket.receive_text()
            # Process authenticated user's message
    except WebSocketDisconnect:
        manager.disconnect(client_id)
```

### Origin Validation

```python
from fastapi import Header

@app.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    origin: str = Header(None)
):
    # Validate origin
    allowed_origins = ["https://myapp.com", "https://www.myapp.com"]
    
    if origin not in allowed_origins:
        await websocket.close(code=1008)
        return
    
    await websocket.accept()
    # Continue...
```

---

## 19.7 Scaling WebSockets

### Redis Adapter Pattern

```python
class RedisWebSocketManager:
    """Distributed WebSocket manager with Redis"""
    
    def __init__(self, redis_url: str):
        self.redis = redis.from_url(redis_url)
        self.local_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, websocket: WebSocket, client_id: str):
        """Connect client"""
        await websocket.accept()
        self.local_connections[client_id] = websocket
        
        # Register in Redis (for other instances to know)
        await self.redis.sadd("connected_clients", client_id)
    
    async def disconnect(self, client_id: str):
        """Disconnect client"""
        if client_id in self.local_connections:
            del self.local_connections[client_id]
        
        await self.redis.srem("connected_clients", client_id)
    
    async def broadcast(self, message: dict):
        """Broadcast to all instances via Redis"""
        await self.redis.publish("broadcast", json.dumps(message))
    
    async def listen_for_broadcasts(self):
        """Listen for broadcasts from other instances"""
        pubsub = self.redis.pubsub()
        await pubsub.subscribe("broadcast")
        
        async for message in pubsub.listen():
            if message["type"] == "message":
                data = json.loads(message["data"])
                # Send to local connections
                for websocket in self.local_connections.values():
                    await websocket.send_json(data)
```

---

## 19.8 PHTN's WebSocket System

### Complete Implementation

```python
class PHTNWebSocketManager:
    """PHTN's WebSocket manager with auth, rooms, and multi-tenant"""
    
    def __init__(self, redis_url: str):
        self.redis = redis.from_url(redis_url)
        self.connections: Dict[str, Connection] = {}
        self.rooms: Dict[str, Set[str]] = {}
    
    async def connect(
        self,
        websocket: WebSocket,
        client_id: str,
        user_id: str,
        tenant_id: str,
        permissions: List[str]
    ):
        """Connect with full context"""
        await websocket.accept()
        
        conn = Connection(
            websocket=websocket,
            client_id=client_id,
            user_id=user_id,
            tenant_id=tenant_id,
            permissions=permissions,
            connected_at=datetime.utcnow(),
            last_heartbeat=datetime.utcnow()
        )
        
        self.connections[client_id] = conn
    
    async def send_to_tenant(self, tenant_id: str, message: dict):
        """Send to all users in tenant"""
        for conn in self.connections.values():
            if conn.tenant_id == tenant_id:
                await conn.websocket.send_json(message)
    
    async def handle_langflow_update(self, flow_id: str, update: dict):
        """Handle LangFlow execution updates"""
        # Get flow owner
        flow = await get_flow(flow_id)
        
        # Send to all users with access
        for conn in self.connections.values():
            if await has_flow_access(conn.user_id, flow_id):
                await conn.websocket.send_json({
                    "type": "langflow_update",
                    "flow_id": flow_id,
                    "update": update
                })
```

---

## 19.9 Hands-On Projects

### Project 19.1: Real-Time Chat
Build complete chat with rooms.

### Project 19.2: Live Dashboard
Real-time metrics and updates.

### Project 19.3: Collaborative Editor
Multiple users editing simultaneously.

### Project 19.4: Notification System
Push notifications via WebSocket.

### Project 19.5: Game Server
Real-time multiplayer game.

---

## 19.10 Key Takeaways

✅ **ConnectionManager handles WebSocket lifecycle**  
✅ **Rooms enable group messaging**  
✅ **Authenticate WebSocket connections**  
✅ **Use Redis for distributed WebSockets**  
✅ **Heartbeat detects stale connections**  
✅ **JSON messages for structured communication**  
✅ **PHTN uses WebSockets for LangFlow updates**  

---

## What's Next?

In **Chapter 20: Message Queuing**, you'll learn:
- Message queue fundamentals
- RabbitMQ and Redis queues
- Task queues
- Background jobs
- Event-driven architecture

**Continue to:** `book/chapters/20_message_queuing.md`

---

**End of Chapter 19**

Total Pages: ~50
