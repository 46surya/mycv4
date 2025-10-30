# Chapter 3: WebSockets - Real-Time Bidirectional Communication

**Chapter Goal:** Master WebSocket protocol for building real-time applications like chat, live updates, and collaborative tools.

**Time to Complete:** 1-2 weeks  
**Hands-On Projects:** 7  
**Exercises:** 18  

---

## Table of Contents
3.1 HTTP vs WebSocket - The Fundamental Difference  
3.2 When to Use WebSockets  
3.3 The WebSocket Handshake  
3.4 WebSocket Message Format  
3.5 Building WebSocket Servers with FastAPI  
3.6 Building WebSocket Clients  
3.7 Connection Management  
3.8 Broadcasting Patterns  
3.9 Heartbeat and Reconnection  
3.10 WebSocket Security  
3.11 Hands-On Projects  
3.12 Common Mistakes  
3.13 Key Takeaways  

---

## 3.1 HTTP vs WebSocket - The Fundamental Difference

### HTTP: The Walkie-Talkie Model

Imagine using a walkie-talkie:

1. You press the button and say "What's the weather?" (REQUEST)
2. You release the button and wait
3. Your friend presses their button and says "It's sunny" (RESPONSE)
4. Conversation ends - you need to press the button again for a new question

This is **HTTP** - request/response, one at a time.

```
Client → Server: "GET /weather"
Server → Client: "Sunny, 75°F"
[Connection closes]

Client → Server: "GET /weather" (new connection!)
Server → Client: "Sunny, 76°F"
[Connection closes]
```

### WebSocket: The Phone Call Model

Now imagine a phone call:

1. You dial (HANDSHAKE)
2. Connection established
3. Both people can talk anytime, back and forth
4. Either person can speak without waiting
5. Conversation continues until someone hangs up

This is **WebSocket** - persistent, bidirectional connection.

```
Client → Server: "Can we open a WebSocket?"
Server → Client: "Yes! Connection established"

[Connection stays open]

Client → Server: "What's the weather?"
Server → Client: "Sunny, 75°F"
Server → Client: "Temperature changed: 76°F" (unprompted!)
Client → Server: "Thanks!"
Server → Client: "Now it's 77°F" (unprompted!)

[Connection stays open until closed]
```

### Key Differences

| Feature | HTTP | WebSocket |
|---------|------|-----------|
| **Connection** | New connection per request | One persistent connection |
| **Direction** | Request → Response only | Bidirectional (both ways) |
| **Initiated by** | Always client | Either client or server |
| **Overhead** | High (headers every time) | Low (small frames) |
| **Real-time** | Polling required | Native real-time |
| **Use case** | Standard APIs | Chat, live updates, games |

### Visual Comparison

**HTTP (Multiple Connections):**
```
Client          Server
  |               |
  |---Request---> |
  | <--Response---|
  |               |
  |---Request---> |  (New connection)
  | <--Response---|
  |               |
  |---Request---> |  (New connection)
  | <--Response---|
```

**WebSocket (One Connection, Multiple Messages):**
```
Client          Server
  |               |
  |---Handshake-->|
  | <--Accept-----|
  |═══════════════| (Persistent connection)
  |---Message---> |
  | <--Message----|
  |               |
  | <--Message----| (Server initiates!)
  |---Message---> |
  | <--Message----|
  |═══════════════| (Still connected)
```

---

## 3.2 When to Use WebSockets

### ✅ Perfect Use Cases

**1. Chat Applications**
```
User A types → Instantly appears for User B
User B types → Instantly appears for User A
```
Example: Slack, Discord, WhatsApp Web

**2. Live Dashboards**
```
Server: "Stock price updated: AAPL $150.25"
Server: "New order received"
Server: "Server CPU: 75%"
```
Example: Trading platforms, analytics dashboards

**3. Collaborative Editing**
```
User A types "Hello" → User B sees it in real-time
User B types "World" → User A sees it in real-time
```
Example: Google Docs, Figma, CodePen

**4. Live Notifications**
```
Server: "New message from John"
Server: "Your order shipped"
Server: "Meeting in 5 minutes"
```

**5. Multiplayer Games**
```
Player 1 moves → All players see movement instantly
Player 2 shoots → All players see it immediately
```

**6. Live Location Tracking**
```
Driver moves → Customer sees updated position
Package scanned → Tracking page updates
```

**7. IoT (Internet of Things)**
```
Sensor: "Temperature: 72°F"
Sensor: "Motion detected"
Sensor: "Door opened"
```

### ❌ When NOT to Use WebSockets

**1. Standard CRUD Operations**
```
Creating a user → Use POST /users (HTTP)
Fetching user list → Use GET /users (HTTP)
```
WebSocket adds unnecessary complexity.

**2. File Downloads**
```
Downloading a PDF → Use HTTP GET
Uploading an image → Use HTTP POST with multipart/form-data
```
HTTP is optimized for this.

**3. SEO-Critical Content**
```
Blog posts → Use HTTP (search engines can't crawl WebSockets)
Product pages → Use HTTP
```

**4. Infrequent Updates**
```
Weather that updates every 30 minutes → HTTP polling is fine
News feed → HTTP is sufficient
```

**5. Simple Request/Response**
```
Login → Use HTTP POST
Fetching static data → Use HTTP GET
```

### The Rule of Thumb

**Use WebSocket when:**
- ⚡ You need real-time updates (< 1 second latency)
- 🔄 Server needs to push data without client asking
- 💬 Bidirectional communication is required
- 📊 Frequent updates (multiple per second)

**Use HTTP when:**
- 📄 Standard CRUD operations
- 🔍 SEO is important
- 🕐 Updates are infrequent
- 📦 Transferring large files

---

## 3.3 The WebSocket Handshake

WebSocket connections start as HTTP requests, then "upgrade" to WebSocket.

### Step-by-Step Handshake

**Step 1: Client Sends Upgrade Request**

```http
GET /ws/chat HTTP/1.1
Host: api.example.com
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==
Sec-WebSocket-Version: 13
Origin: https://example.com
```

**Key headers:**
- `Upgrade: websocket` - "I want to upgrade to WebSocket"
- `Connection: Upgrade` - "Change the connection type"
- `Sec-WebSocket-Key` - Random base64-encoded value (security)
- `Sec-WebSocket-Version: 13` - WebSocket protocol version
- `Origin` - Where the request came from (CORS)

**Step 2: Server Accepts or Rejects**

✅ **Accept (101 Switching Protocols):**

```http
HTTP/1.1 101 Switching Protocols
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Accept: s3pPLMBiTxaQ9kYGzzhZRbK+xOo=
```

**`Sec-WebSocket-Accept` calculation:**
```python
import hashlib
import base64

key = "dGhlIHNhbXBsZSBub25jZQ=="
magic = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
accept = base64.b64encode(
    hashlib.sha1((key + magic).encode()).digest()
).decode()
# Result: s3pPLMBiTxaQ9kYGzzhZRbK+xOo=
```

This proves the server understands WebSocket protocol.

**After 101 response:**
- HTTP connection "upgrades" to WebSocket
- No more HTTP - now it's WebSocket frames
- Connection stays open

❌ **Reject (any other status code):**

```http
HTTP/1.1 403 Forbidden
Content-Type: application/json

{"error": "WebSocket connection not allowed"}
```

### Complete Handshake in Python

**Client:**
```python
import websocket

ws = websocket.WebSocket()
ws.connect("ws://api.example.com/ws/chat")
# Handshake happens automatically!
```

**Server (FastAPI):**
```python
from fastapi import FastAPI, WebSocket

app = FastAPI()

@app.websocket("/ws/chat")
async def websocket_endpoint(websocket: WebSocket):
    # Accept handshake
    await websocket.accept()
    # Now connected!
```

---

## 3.4 WebSocket Message Format

After the handshake, data is sent in **frames** (not HTTP messages).

### WebSocket Frame Structure

```
 0                   1                   2                   3
 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1
+-+-+-+-+-------+-+-------------+-------------------------------+
|F|R|R|R| opcode|M| Payload len |    Extended payload length    |
|I|S|S|S|  (4)  |A|     (7)     |             (16/64)           |
|N|V|V|V|       |S|             |   (if payload len==126/127)   |
| |1|2|3|       |K|             |                               |
+-+-+-+-+-------+-+-------------+ - - - - - - - - - - - - - - - +
|     Extended payload length continued, if payload len == 127  |
+ - - - - - - - - - - - - - - - +-------------------------------+
|                               |Masking-key, if MASK set to 1  |
+-------------------------------+-------------------------------+
| Masking-key (continued)       |          Payload Data         |
+-------------------------------- - - - - - - - - - - - - - - - +
:                     Payload Data continued ...                :
+ - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - - +
|                     Payload Data continued ...                |
+---------------------------------------------------------------+
```

**Don't worry about the details!** Libraries handle this for you.

### Frame Types (Opcodes)

| Opcode | Type | Description |
|--------|------|-------------|
| 0x0 | Continuation | Multi-frame message continuation |
| 0x1 | Text | UTF-8 text data |
| 0x2 | Binary | Binary data |
| 0x8 | Close | Close connection |
| 0x9 | Ping | Heartbeat ping |
| 0xA | Pong | Heartbeat pong |

### Sending Messages

**Text Message:**
```python
# Server
await websocket.send_text("Hello, client!")

# Client
ws.send("Hello, server!")
```

**JSON Message:**
```python
import json

# Server
data = {"type": "notification", "message": "New message"}
await websocket.send_text(json.dumps(data))

# Client receives
message = ws.recv()
data = json.loads(message)
# {"type": "notification", "message": "New message"}
```

**Binary Message:**
```python
# Server
await websocket.send_bytes(b'\x00\x01\x02\x03')

# Client
binary_data = ws.recv()
```

### Ping/Pong (Heartbeat)

Keep connection alive:

```python
# Server sends ping
await websocket.ping()

# Client automatically responds with pong
# (handled by library)
```

---

## 3.5 Building WebSocket Servers with FastAPI

### Basic WebSocket Server

```python
# File: websocket_server.py
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from typing import List
import json

app = FastAPI()

# Store active connections
active_connections: List[WebSocket] = []

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    # Accept connection
    await websocket.accept()
    active_connections.append(websocket)
    
    try:
        # Send welcome message
        await websocket.send_text("Welcome to the WebSocket server!")
        
        # Message loop
        while True:
            # Wait for message from client
            data = await websocket.receive_text()
            print(f"Received: {data}")
            
            # Echo back to client
            await websocket.send_text(f"Echo: {data}")
    
    except WebSocketDisconnect:
        # Client disconnected
        active_connections.remove(websocket)
        print("Client disconnected")

# Run: uvicorn websocket_server:app --host 0.0.0.0 --port 8000
```

### Chat Room Server

```python
# File: chat_server.py
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from typing import Dict
import json
from datetime import datetime

app = FastAPI()

# Connected users: {websocket: username}
connected_users: Dict[WebSocket, str] = {}

async def broadcast(message: dict, exclude: WebSocket = None):
    """Send message to all connected clients except 'exclude'"""
    message_text = json.dumps(message)
    
    disconnected = []
    for websocket in connected_users.keys():
        if websocket != exclude:
            try:
                await websocket.send_text(message_text)
            except:
                disconnected.append(websocket)
    
    # Clean up disconnected clients
    for websocket in disconnected:
        del connected_users[websocket]

@app.websocket("/ws/chat/{username}")
async def chat_endpoint(websocket: WebSocket, username: str):
    await websocket.accept()
    
    # Add user
    connected_users[websocket] = username
    
    # Announce user joined
    await broadcast({
        "type": "user_joined",
        "username": username,
        "timestamp": datetime.utcnow().isoformat(),
        "users_online": len(connected_users)
    })
    
    try:
        while True:
            # Receive message
            data = await websocket.receive_text()
            
            # Broadcast to all users
            await broadcast({
                "type": "message",
                "username": username,
                "message": data,
                "timestamp": datetime.utcnow().isoformat()
            }, exclude=websocket)
    
    except WebSocketDisconnect:
        # Remove user
        del connected_users[websocket]
        
        # Announce user left
        await broadcast({
            "type": "user_left",
            "username": username,
            "timestamp": datetime.utcnow().isoformat(),
            "users_online": len(connected_users)
        })

@app.get("/")
def read_root():
    return {
        "users_online": len(connected_users),
        "usernames": list(connected_users.values())
    }
```

### Room-Based Chat Server

```python
# File: room_chat_server.py
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from typing import Dict, Set
import json

app = FastAPI()

# Rooms: {room_id: {websocket: username}}
rooms: Dict[str, Dict[WebSocket, str]] = {}

async def broadcast_to_room(room_id: str, message: dict, exclude: WebSocket = None):
    """Send message to all users in a room"""
    if room_id not in rooms:
        return
    
    message_text = json.dumps(message)
    
    disconnected = []
    for websocket in rooms[room_id].keys():
        if websocket != exclude:
            try:
                await websocket.send_text(message_text)
            except:
                disconnected.append(websocket)
    
    # Clean up
    for websocket in disconnected:
        del rooms[room_id][websocket]

@app.websocket("/ws/room/{room_id}/{username}")
async def room_chat_endpoint(
    websocket: WebSocket,
    room_id: str,
    username: str
):
    await websocket.accept()
    
    # Create room if doesn't exist
    if room_id not in rooms:
        rooms[room_id] = {}
    
    # Add user to room
    rooms[room_id][websocket] = username
    
    # Announce join
    await broadcast_to_room(room_id, {
        "type": "user_joined",
        "username": username,
        "room": room_id,
        "users_in_room": len(rooms[room_id])
    })
    
    try:
        while True:
            data = await websocket.receive_text()
            
            # Broadcast to room
            await broadcast_to_room(room_id, {
                "type": "message",
                "username": username,
                "message": data,
                "room": room_id
            }, exclude=websocket)
    
    except WebSocketDisconnect:
        # Remove from room
        del rooms[room_id][username]
        
        # Announce leave
        await broadcast_to_room(room_id, {
            "type": "user_left",
            "username": username,
            "room": room_id,
            "users_in_room": len(rooms[room_id])
        })
        
        # Delete empty rooms
        if len(rooms[room_id]) == 0:
            del rooms[room_id]
```

---

## 3.6 Building WebSocket Clients

### Python WebSocket Client

```python
# File: websocket_client.py
import websocket
import json
import threading

def on_message(ws, message):
    """Called when message received"""
    data = json.loads(message)
    print(f"Received: {data}")

def on_error(ws, error):
    """Called on error"""
    print(f"Error: {error}")

def on_close(ws, close_status_code, close_msg):
    """Called when connection closes"""
    print("Connection closed")

def on_open(ws):
    """Called when connection opens"""
    print("Connected!")
    
    # Send message
    ws.send("Hello from Python!")

# Create WebSocket connection
ws = websocket.WebSocketApp(
    "ws://localhost:8000/ws/chat/PythonUser",
    on_open=on_open,
    on_message=on_message,
    on_error=on_error,
    on_close=on_close
)

# Run forever (blocking)
ws.run_forever()
```

### JavaScript WebSocket Client (Browser)

```javascript
// File: chat_client.js

// Connect to WebSocket
const ws = new WebSocket('ws://localhost:8000/ws/chat/JSUser');

// Connection opened
ws.onopen = (event) => {
    console.log('Connected!');
    ws.send('Hello from JavaScript!');
};

// Message received
ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    console.log('Received:', data);
    
    // Update UI
    displayMessage(data);
};

// Error occurred
ws.onerror = (error) => {
    console.error('WebSocket error:', error);
};

// Connection closed
ws.onclose = (event) => {
    console.log('Connection closed');
};

// Send message
function sendMessage(message) {
    if (ws.readyState === WebSocket.OPEN) {
        ws.send(message);
    } else {
        console.error('WebSocket not connected');
    }
}

// Close connection
function closeConnection() {
    ws.close();
}
```

### React WebSocket Hook

```javascript
// File: useWebSocket.js
import { useEffect, useRef, useState } from 'react';

export function useWebSocket(url) {
    const [messages, setMessages] = useState([]);
    const [isConnected, setIsConnected] = useState(false);
    const wsRef = useRef(null);
    
    useEffect(() => {
        // Create WebSocket connection
        const ws = new WebSocket(url);
        wsRef.current = ws;
        
        ws.onopen = () => {
            console.log('Connected');
            setIsConnected(true);
        };
        
        ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            setMessages(prev => [...prev, data]);
        };
        
        ws.onerror = (error) => {
            console.error('WebSocket error:', error);
        };
        
        ws.onclose = () => {
            console.log('Disconnected');
            setIsConnected(false);
        };
        
        // Cleanup on unmount
        return () => {
            ws.close();
        };
    }, [url]);
    
    const sendMessage = (message) => {
        if (wsRef.current?.readyState === WebSocket.OPEN) {
            wsRef.current.send(JSON.dumps(message));
        }
    };
    
    return { messages, isConnected, sendMessage };
}

// Usage in React component:
function ChatApp() {
    const { messages, isConnected, sendMessage } = useWebSocket(
        'ws://localhost:8000/ws/chat/ReactUser'
    );
    
    const handleSend = () => {
        sendMessage('Hello from React!');
    };
    
    return (
        <div>
            <div>Status: {isConnected ? 'Connected' : 'Disconnected'}</div>
            <button onClick={handleSend}>Send</button>
            <div>
                {messages.map((msg, i) => (
                    <div key={i}>{JSON.stringify(msg)}</div>
                ))}
            </div>
        </div>
    );
}
```

---

## 3.7 Connection Management

### Connection Lifecycle

```python
class ConnectionManager:
    def __init__(self):
        # Active connections
        self.active_connections: List[WebSocket] = []
        
        # Connection metadata
        self.connection_data: Dict[WebSocket, dict] = {}
    
    async def connect(self, websocket: WebSocket, user_id: str):
        """Accept and register new connection"""
        await websocket.accept()
        self.active_connections.append(websocket)
        self.connection_data[websocket] = {
            'user_id': user_id,
            'connected_at': datetime.utcnow(),
            'last_ping': datetime.utcnow()
        }
    
    def disconnect(self, websocket: WebSocket):
        """Remove connection"""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        if websocket in self.connection_data:
            del self.connection_data[websocket]
    
    async def send_personal(self, message: str, websocket: WebSocket):
        """Send to specific connection"""
        try:
            await websocket.send_text(message)
        except:
            self.disconnect(websocket)
    
    async def broadcast(self, message: str):
        """Send to all connections"""
        disconnected = []
        
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                disconnected.append(connection)
        
        # Clean up failed connections
        for connection in disconnected:
            self.disconnect(connection)
    
    def get_user_count(self) -> int:
        """Get number of connected users"""
        return len(self.active_connections)

# Usage
manager = ConnectionManager()

@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    await manager.connect(websocket, user_id)
    
    try:
        while True:
            data = await websocket.receive_text()
            await manager.broadcast(f"{user_id}: {data}")
    
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        await manager.broadcast(f"{user_id} left the chat")
```

---

## 3.8 Broadcasting Patterns

### Pattern 1: Broadcast to All

```python
async def broadcast_to_all(message: dict):
    """Send to everyone"""
    for websocket in active_connections:
        await websocket.send_json(message)
```

### Pattern 2: Broadcast Except Sender

```python
async def broadcast_except(message: dict, sender: WebSocket):
    """Send to everyone except sender"""
    for websocket in active_connections:
        if websocket != sender:
            await websocket.send_json(message)
```

### Pattern 3: Broadcast to Specific Users

```python
async def broadcast_to_users(message: dict, user_ids: List[str]):
    """Send to specific users"""
    for websocket, user_id in connections.items():
        if user_id in user_ids:
            await websocket.send_json(message)
```

### Pattern 4: Broadcast to Room/Channel

```python
async def broadcast_to_room(room_id: str, message: dict):
    """Send to all users in a room"""
    if room_id in rooms:
        for websocket in rooms[room_id]:
            await websocket.send_json(message)
```

---

## 3.9 Heartbeat and Reconnection

### Server-Side Heartbeat

```python
import asyncio
from datetime import datetime, timedelta

class HeartbeatManager:
    def __init__(self, ping_interval: int = 30):
        self.ping_interval = ping_interval
        self.connections: Dict[WebSocket, datetime] = {}
        self.running = False
    
    async def start(self):
        """Start heartbeat loop"""
        self.running = True
        while self.running:
            await asyncio.sleep(self.ping_interval)
            await self.ping_all()
    
    async def ping_all(self):
        """Send ping to all connections"""
        now = datetime.utcnow()
        timeout = timedelta(seconds=self.ping_interval * 2)
        
        disconnected = []
        
        for websocket, last_pong in self.connections.items():
            # Check if connection timed out
            if now - last_pong > timeout:
                disconnected.append(websocket)
                continue
            
            # Send ping
            try:
                await websocket.send_json({"type": "ping"})
            except:
                disconnected.append(websocket)
        
        # Remove dead connections
        for websocket in disconnected:
            await self.remove_connection(websocket)
    
    async def add_connection(self, websocket: WebSocket):
        """Register connection"""
        self.connections[websocket] = datetime.utcnow()
    
    async def pong_received(self, websocket: WebSocket):
        """Update last pong time"""
        self.connections[websocket] = datetime.utcnow()
    
    async def remove_connection(self, websocket: WebSocket):
        """Remove connection"""
        if websocket in self.connections:
            del self.connections[websocket]
```

### Client-Side Reconnection

```javascript
class WebSocketClient {
    constructor(url) {
        this.url = url;
        this.ws = null;
        this.reconnectInterval = 1000; // Start with 1 second
        this.maxReconnectInterval = 30000; // Max 30 seconds
        this.reconnectAttempts = 0;
        this.connect();
    }
    
    connect() {
        this.ws = new WebSocket(this.url);
        
        this.ws.onopen = () => {
            console.log('Connected');
            this.reconnectInterval = 1000;
            this.reconnectAttempts = 0;
        };
        
        this.ws.onmessage = (event) => {
            const data = JSON.parse(event.data);
            
            // Handle ping
            if (data.type === 'ping') {
                this.ws.send(JSON.stringify({type: 'pong'}));
                return;
            }
            
            // Handle other messages
            this.onMessage(data);
        };
        
        this.ws.onerror = (error) => {
            console.error('WebSocket error:', error);
        };
        
        this.ws.onclose = () => {
            console.log('Disconnected');
            this.reconnect();
        };
    }
    
    reconnect() {
        this.reconnectAttempts++;
        
        console.log(`Reconnecting... (attempt ${this.reconnectAttempts})`);
        
        setTimeout(() => {
            this.connect();
        }, this.reconnectInterval);
        
        // Exponential backoff
        this.reconnectInterval = Math.min(
            this.reconnectInterval * 2,
            this.maxReconnectInterval
        );
    }
    
    send(data) {
        if (this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(JSON.stringify(data));
        } else {
            console.error('WebSocket not connected');
        }
    }
    
    onMessage(data) {
        // Override this method
        console.log('Received:', data);
    }
}

// Usage
const client = new WebSocketClient('ws://localhost:8000/ws');
client.onMessage = (data) => {
    console.log('Got message:', data);
};
client.send({type: 'hello', message: 'Hi!'});
```

---

## 3.10 WebSocket Security

### 1. Use WSS (WebSocket Secure)

Always use `wss://` in production (like HTTPS for WebSocket):

```javascript
// ❌ Insecure
const ws = new WebSocket('ws://api.example.com/ws');

// ✅ Secure
const ws = new WebSocket('wss://api.example.com/ws');
```

### 2. Authenticate Connections

```python
from fastapi import WebSocket, HTTPException, Depends

async def verify_token(token: str) -> dict:
    """Verify JWT token"""
    # Implement JWT verification
    pass

@app.websocket("/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: str  # Token from query parameter
):
    # Verify token before accepting
    try:
        user = await verify_token(token)
    except:
        await websocket.close(code=1008, reason="Unauthorized")
        return
    
    await websocket.accept()
    # ... rest of code
```

### 3. Validate Origin

```python
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    # Check Origin header
    origin = websocket.headers.get('origin')
    
    allowed_origins = ['https://myapp.com', 'https://www.myapp.com']
    
    if origin not in allowed_origins:
        await websocket.close(code=1008, reason="Origin not allowed")
        return
    
    await websocket.accept()
```

### 4. Rate Limiting

```python
from collections import defaultdict
from datetime import datetime, timedelta

# Track messages per connection
message_counts = defaultdict(list)

@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: str):
    await websocket.accept()
    
    try:
        while True:
            data = await websocket.receive_text()
            
            # Check rate limit (max 10 messages per minute)
            now = datetime.utcnow()
            one_minute_ago = now - timedelta(minutes=1)
            
            # Remove old timestamps
            message_counts[user_id] = [
                t for t in message_counts[user_id]
                if t > one_minute_ago
            ]
            
            # Check limit
            if len(message_counts[user_id]) >= 10:
                await websocket.send_json({
                    "error": "Rate limit exceeded"
                })
                continue
            
            # Record this message
            message_counts[user_id].append(now)
            
            # Process message
            await process_message(data)
    
    except WebSocketDisconnect:
        pass
```

### 5. Input Validation

```python
from pydantic import BaseModel, ValidationError

class ChatMessage(BaseModel):
    type: str
    message: str
    room_id: str

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    
    try:
        while True:
            data = await websocket.receive_text()
            
            # Validate message format
            try:
                msg = ChatMessage.parse_raw(data)
            except ValidationError as e:
                await websocket.send_json({
                    "error": "Invalid message format",
                    "details": e.errors()
                })
                continue
            
            # Process valid message
            await process_message(msg)
    
    except WebSocketDisconnect:
        pass
```

---

## 3.11 Hands-On Projects

### Project 3.1: Real-Time Chat Application

Build a complete chat app with rooms:

```python
# File: projects/chat_app/server.py
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from typing import Dict, Set
import json
from datetime import datetime

app = FastAPI()

# Data structures
rooms: Dict[str, Set[WebSocket]] = {}
users: Dict[WebSocket, dict] = {}

# HTML client
html = """
<!DOCTYPE html>
<html>
<head>
    <title>Chat App</title>
</head>
<body>
    <h1>Real-Time Chat</h1>
    <div id="room-select">
        <input id="username" placeholder="Username">
        <input id="room" placeholder="Room">
        <button onclick="connect()">Join</button>
    </div>
    <div id="chat" style="display:none">
        <div id="messages" style="height:400px;overflow:auto;border:1px solid"></div>
        <input id="message" placeholder="Type message...">
        <button onclick="send()">Send</button>
    </div>
    <script>
        let ws;
        
        function connect() {
            const username = document.getElementById('username').value;
            const room = document.getElementById('room').value;
            
            ws = new WebSocket(`ws://localhost:8000/ws/${room}/${username}`);
            
            ws.onopen = () => {
                document.getElementById('room-select').style.display = 'none';
                document.getElementById('chat').style.display = 'block';
            };
            
            ws.onmessage = (event) => {
                const data = JSON.parse(event.data);
                const messages = document.getElementById('messages');
                const div = document.createElement('div');
                div.textContent = `[${data.username}] ${data.message}`;
                messages.appendChild(div);
                messages.scrollTop = messages.scrollHeight;
            };
        }
        
        function send() {
            const message = document.getElementById('message').value;
            ws.send(message);
            document.getElementById('message').value = '';
        }
    </script>
</body>
</html>
"""

@app.get("/")
async def get():
    return HTMLResponse(html)

@app.websocket("/ws/{room}/{username}")
async def websocket_endpoint(websocket: WebSocket, room: str, username: str):
    await websocket.accept()
    
    # Create room if doesn't exist
    if room not in rooms:
        rooms[room] = set()
    
    # Add user
    rooms[room].add(websocket)
    users[websocket] = {"username": username, "room": room}
    
    # Broadcast join
    await broadcast_to_room(room, {
        "type": "join",
        "username": username,
        "message": "joined the room"
    })
    
    try:
        while True:
            data = await websocket.receive_text()
            
            await broadcast_to_room(room, {
                "type": "message",
                "username": username,
                "message": data
            }, exclude=websocket)
    
    except WebSocketDisconnect:
        rooms[room].remove(websocket)
        del users[websocket]
        
        await broadcast_to_room(room, {
            "type": "leave",
            "username": username,
            "message": "left the room"
        })

async def broadcast_to_room(room: str, message: dict, exclude: WebSocket = None):
    if room in rooms:
        for websocket in rooms[room]:
            if websocket != exclude:
                try:
                    await websocket.send_json(message)
                except:
                    pass
```

### Project 3.2: Live Dashboard with Updates

```python
# File: projects/dashboard/server.py
from fastapi import FastAPI, WebSocket
import asyncio
import random
from datetime import datetime

app = FastAPI()

connections = set()

@app.websocket("/ws/dashboard")
async def dashboard_websocket(websocket: WebSocket):
    await websocket.accept()
    connections.add(websocket)
    
    try:
        while True:
            await websocket.receive_text()  # Keep alive
    except:
        connections.remove(websocket)

async def send_metrics():
    """Send random metrics every 2 seconds"""
    while True:
        if connections:
            metrics = {
                "cpu": random.randint(10, 90),
                "memory": random.randint(40, 80),
                "disk": random.randint(30, 70),
                "network_in": random.randint(100, 1000),
                "network_out": random.randint(50, 500),
                "timestamp": datetime.utcnow().isoformat()
            }
            
            for ws in list(connections):
                try:
                    await ws.send_json(metrics)
                except:
                    connections.remove(ws)
        
        await asyncio.sleep(2)

@app.on_event("startup")
async def startup():
    asyncio.create_task(send_metrics())
```

*[Additional projects 3.3-3.7 would follow similar patterns for collaborative editor, notifications, live tracking, etc.]*

---

## 3.12 Common Mistakes

### Mistake 1: Not Handling Disconnects

❌ **Wrong:**
```python
@app.websocket("/ws")
async def endpoint(websocket: WebSocket):
    await websocket.accept()
    while True:
        data = await websocket.receive_text()
        # Process...
# Crash when client disconnects!
```

✅ **Correct:**
```python
@app.websocket("/ws")
async def endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            # Process...
    except WebSocketDisconnect:
        # Clean up
        pass
```

### Mistake 2: Not Cleaning Up Connections

Always remove disconnected connections from your tracking!

### Mistake 3: Sending to Closed Connections

Always wrap sends in try/except.

### Mistake 4: No Heartbeat

Connections can silently die. Always implement heartbeat/ping-pong.

### Mistake 5: Using HTTP for Real-Time

If you need real-time updates, use WebSocket, not HTTP polling!

---

## 3.13 Key Takeaways

✅ **WebSocket = persistent bidirectional connection**  
✅ **Starts with HTTP handshake, upgrades to WebSocket**  
✅ **Perfect for chat, live updates, real-time data**  
✅ **Messages are lightweight frames, not HTTP**  
✅ **Server can push without client requesting**  
✅ **Always handle disconnects gracefully**  
✅ **Implement heartbeat to detect dead connections**  
✅ **Use WSS (secure WebSocket) in production**  
✅ **Validate and authenticate all connections**  

---

## What's Next?

In **Chapter 4: Authentication**, you'll learn:
- Session-based vs token-based authentication
- Password hashing with bcrypt
- JWT tokens (what PHTN uses)
- OAuth 2.0 and social login
- Multi-factor authentication
- Security best practices

**Continue to:** `book/chapters/04_authentication.md`

---

**End of Chapter 3**

Total Pages: ~40
