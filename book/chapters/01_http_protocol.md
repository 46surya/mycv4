# Chapter 1: HTTP Protocol - The Language of the Web

**Chapter Goal:** Understand HTTP from the ground up - requests, responses, methods, status codes, and headers.

**Time to Complete:** 1 week  
**Hands-On Projects:** 5  
**Exercises:** 15  

---

## Table of Contents
1.1 Introduction to HTTP  
1.2 The HTTP Request  
1.3 The HTTP Response  
1.4 HTTP Methods Deep Dive  
1.5 HTTP Status Codes  
1.6 HTTP Headers Explained  
1.7 HTTPS and Security  
1.8 HTTP Caching  
1.9 CORS (Cross-Origin Resource Sharing)  
1.10 HTTP/1.1 vs HTTP/2 vs HTTP/3  
1.11 Hands-On Practice Projects  
1.12 Common Mistakes to Avoid  
1.13 Key Takeaways  

---

## 1.1 Introduction to HTTP

### What is HTTP?

Imagine you're at a restaurant:

1. You (the **client**) look at the menu and decide what you want
2. You call the waiter and say: "I'd like the pasta, please" (the **request**)
3. The waiter goes to the kitchen (the **server**) with your order
4. The chef prepares your pasta
5. The waiter brings it back to you (the **response**)

This is exactly how **HTTP (HyperText Transfer Protocol)** works!

**HTTP** is the foundation of communication on the World Wide Web. Every time you visit a website, watch a video, or send a message online, HTTP is working behind the scenes.

### Key Characteristics of HTTP

1. **Client-Server Model**: One side asks (client), the other answers (server)
2. **Request-Response**: Always follows this pattern - no response without a request
3. **Stateless**: Each request is independent; the server doesn't "remember" you
4. **Text-Based**: Messages are human-readable (mostly)
5. **Application Layer**: Works on top of TCP/IP

### The Evolution of HTTP

```
1991: HTTP/0.9  (One-line protocol, GET only)
1996: HTTP/1.0  (Headers, status codes, POST)
1997: HTTP/1.1  (Persistent connections, chunked transfer)
2015: HTTP/2    (Binary protocol, multiplexing, server push)
2020: HTTP/3    (QUIC protocol, faster and more reliable)
```

---

## 1.2 The HTTP Request

Every HTTP request has three parts:

```
1. Request Line (What you want)
2. Headers (Extra information)
3. Body (Data you're sending - optional)
```

### Anatomy of an HTTP Request

```http
GET /api/users/123 HTTP/1.1
Host: api.example.com
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64)
Accept: application/json
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Content-Type: application/json
```

Let's break this down line by line:

### 1. Request Line

```http
GET /api/users/123 HTTP/1.1
```

This line has three parts:

**Part 1: HTTP Method** (`GET`)
- Tells the server what ACTION you want to perform
- Like saying "Show me" vs "Create" vs "Delete"

**Part 2: Request Target** (`/api/users/123`)
- The PATH to the resource you want
- Called the **URI** (Uniform Resource Identifier)
- Think of it like an address: `/api/users/123` means "user with ID 123 in the users resource"

**Part 3: HTTP Version** (`HTTP/1.1`)
- Which version of HTTP you're speaking
- Ensures client and server understand each other

### 2. Request Headers

Headers are like sticky notes attached to your request, providing extra context.

```http
Host: api.example.com
```
- **Required in HTTP/1.1**
- Tells which domain you're talking to
- Why? One server can host multiple websites

```http
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64)
```
- Identifies your browser or application
- Helps servers optimize responses
- Format: `Mozilla/5.0 (Platform) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/96.0.4664.110`

```http
Accept: application/json
```
- What format you want the response in
- Common values:
  - `application/json` - JSON data
  - `text/html` - HTML webpage
  - `application/xml` - XML data
  - `image/png` - PNG image
  - `*/*` - Anything

```http
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```
- Your credentials
- Proves you have permission
- We'll learn about this deeply in Chapter 4

```http
Content-Type: application/json
```
- Format of YOUR request body (for POST/PUT requests)
- Tells server how to parse your data

### 3. Request Body (Optional)

Only present for POST, PUT, PATCH requests (methods that send data):

```http
POST /api/users HTTP/1.1
Host: api.example.com
Content-Type: application/json
Content-Length: 67

{
  "name": "John Doe",
  "email": "john@example.com",
  "role": "user"
}
```

The blank line separates headers from body!

---

## 1.3 The HTTP Response

After the server processes your request, it sends back a response:

```http
HTTP/1.1 200 OK
Content-Type: application/json
Content-Length: 124
Date: Tue, 29 Oct 2025 12:00:00 GMT
Server: nginx/1.18.0
X-Request-ID: 7f3e9a2b-4c1d-4e8f-9b3a-5d7e8f9a0b1c

{
  "user_id": "123",
  "name": "John Doe",
  "email": "john@example.com",
  "role": "admin",
  "created_at": "2025-01-15T10:30:00Z"
}
```

### Anatomy of an HTTP Response

### 1. Status Line

```http
HTTP/1.1 200 OK
```

**Part 1: HTTP Version** (`HTTP/1.1`)
**Part 2: Status Code** (`200`)
- Three-digit number indicating result
- We'll cover all of them in section 1.5

**Part 3: Reason Phrase** (`OK`)
- Human-readable description
- Just for humans; code is what matters

### 2. Response Headers

```http
Content-Type: application/json
```
- Format of the response body
- Tells your client how to parse the data

```http
Content-Length: 124
```
- Size of the response body in bytes
- Helps client know when full response is received

```http
Date: Tue, 29 Oct 2025 12:00:00 GMT
```
- When the response was generated
- Always in GMT/UTC

```http
Server: nginx/1.18.0
```
- What server software is running
- Often hidden in production for security

```http
X-Request-ID: 7f3e9a2b-4c1d-4e8f-9b3a-5d7e8f9a0b1c
```
- Custom header for tracing
- Headers starting with `X-` are custom/non-standard
- Useful for debugging

### 3. Response Body

```json
{
  "user_id": "123",
  "name": "John Doe",
  "email": "john@example.com",
  "role": "admin",
  "created_at": "2025-01-15T10:30:00Z"
}
```

The actual data you requested!

---

## 1.4 HTTP Methods Deep Dive

HTTP methods (also called **verbs**) tell the server what action you want to perform.

### GET - Retrieve Data

**Purpose:** Read/retrieve a resource  
**Has Body:** No  
**Safe:** Yes (doesn't modify data)  
**Idempotent:** Yes (same result every time)

**Examples:**

```http
GET /api/users HTTP/1.1
```
→ Get list of all users

```http
GET /api/users/123 HTTP/1.1
```
→ Get user with ID 123

```http
GET /api/users?role=admin&status=active HTTP/1.1
```
→ Get users filtered by role and status

**In Python:**

```python
import requests

# Get all users
response = requests.get('https://api.example.com/api/users')
users = response.json()

# Get specific user
response = requests.get('https://api.example.com/api/users/123')
user = response.json()

# Get with filters
response = requests.get(
    'https://api.example.com/api/users',
    params={'role': 'admin', 'status': 'active'}
)
filtered_users = response.json()
```

### POST - Create New Resource

**Purpose:** Create a new resource  
**Has Body:** Yes  
**Safe:** No (modifies server state)  
**Idempotent:** No (creates new resource each time)

**Example:**

```http
POST /api/users HTTP/1.1
Host: api.example.com
Content-Type: application/json

{
  "name": "Jane Doe",
  "email": "jane@example.com",
  "role": "user"
}
```

**Response:**

```http
HTTP/1.1 201 Created
Location: /api/users/456
Content-Type: application/json

{
  "user_id": "456",
  "name": "Jane Doe",
  "email": "jane@example.com",
  "role": "user",
  "created_at": "2025-10-29T12:00:00Z"
}
```

**In Python:**

```python
new_user = {
    'name': 'Jane Doe',
    'email': 'jane@example.com',
    'role': 'user'
}

response = requests.post(
    'https://api.example.com/api/users',
    json=new_user  # Automatically sets Content-Type: application/json
)

print(response.status_code)  # 201
created_user = response.json()
print(f"Created user ID: {created_user['user_id']}")
```

### PUT - Update Entire Resource

**Purpose:** Replace entire resource  
**Has Body:** Yes  
**Safe:** No  
**Idempotent:** Yes (same result if called multiple times)

**Example:**

```http
PUT /api/users/123 HTTP/1.1
Host: api.example.com
Content-Type: application/json

{
  "name": "John Smith",
  "email": "john.smith@example.com",
  "role": "admin"
}
```

⚠️ **Important:** PUT replaces the ENTIRE resource. All fields must be provided.

**In Python:**

```python
updated_user = {
    'name': 'John Smith',
    'email': 'john.smith@example.com',
    'role': 'admin'
}

response = requests.put(
    'https://api.example.com/api/users/123',
    json=updated_user
)

print(response.status_code)  # 200
```

### PATCH - Update Part of Resource

**Purpose:** Modify specific fields  
**Has Body:** Yes  
**Safe:** No  
**Idempotent:** Usually yes (depends on implementation)

**Example:**

```http
PATCH /api/users/123 HTTP/1.1
Host: api.example.com
Content-Type: application/json

{
  "role": "moderator"
}
```

✅ Only the `role` field changes; other fields stay the same.

**In Python:**

```python
# Only update role
response = requests.patch(
    'https://api.example.com/api/users/123',
    json={'role': 'moderator'}
)

print(response.status_code)  # 200
```

### DELETE - Remove Resource

**Purpose:** Delete a resource  
**Has Body:** Usually no  
**Safe:** No  
**Idempotent:** Yes (deleting twice has same effect)

**Example:**

```http
DELETE /api/users/123 HTTP/1.1
Host: api.example.com
```

**Response:**

```http
HTTP/1.1 204 No Content
```

**In Python:**

```python
response = requests.delete('https://api.example.com/api/users/123')
print(response.status_code)  # 204 (No Content)
```

### HEAD - Get Headers Only

**Purpose:** Like GET but without the body  
**Has Body:** No  
**Safe:** Yes  
**Idempotent:** Yes

**Use Case:** Check if resource exists without downloading it

```http
HEAD /api/users/123 HTTP/1.1
```

**In Python:**

```python
response = requests.head('https://api.example.com/api/users/123')
print(response.headers)
# No body is returned, saving bandwidth
```

### OPTIONS - Get Allowed Methods

**Purpose:** Ask what methods are supported  
**Has Body:** Usually no  
**Safe:** Yes  
**Idempotent:** Yes

**Example:**

```http
OPTIONS /api/users HTTP/1.1
```

**Response:**

```http
HTTP/1.1 200 OK
Allow: GET, POST, PUT, DELETE, HEAD, OPTIONS
```

### Method Comparison Table

| Method | Purpose | Has Body | Safe | Idempotent | Cache-able |
|--------|---------|----------|------|------------|------------|
| GET | Retrieve | No | ✅ | ✅ | ✅ |
| POST | Create | Yes | ❌ | ❌ | ❌ |
| PUT | Replace | Yes | ❌ | ✅ | ❌ |
| PATCH | Update | Yes | ❌ | ⚠️ | ❌ |
| DELETE | Remove | No | ❌ | ✅ | ❌ |
| HEAD | Headers | No | ✅ | ✅ | ✅ |
| OPTIONS | Methods | No | ✅ | ✅ | ❌ |

---

## 1.5 HTTP Status Codes

Status codes tell you the result of your request. They're grouped into 5 categories:

```
1xx - Informational (Server is thinking...)
2xx - Success (Yay! It worked!)
3xx - Redirection (Go somewhere else)
4xx - Client Error (You messed up)
5xx - Server Error (We messed up)
```

### 1xx - Informational Responses

Rarely seen in practice. The request is still being processed.

**100 Continue**
```
Client: I want to send a large file, OK?
Server: 100 Continue - Yes, send it!
```

**101 Switching Protocols**
```
Used when upgrading from HTTP to WebSocket
We'll see this in Chapter 3!
```

### 2xx - Success

**200 OK**
- Everything worked perfectly
- Most common success code
- Used for successful GET, PUT, PATCH

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"message": "Success!"}
```

**201 Created**
- Resource successfully created
- Used for successful POST
- Should include `Location` header with new resource URL

```http
HTTP/1.1 201 Created
Location: /api/users/789
Content-Type: application/json

{"user_id": "789", "name": "New User"}
```

**202 Accepted**
- Request accepted for processing
- Processing hasn't completed yet
- Used for async operations

```http
HTTP/1.1 202 Accepted
Content-Type: application/json

{"job_id": "abc123", "status": "processing"}
```

**204 No Content**
- Success, but no body to return
- Common for successful DELETE
- Saves bandwidth

```http
HTTP/1.1 204 No Content
```

### 3xx - Redirection

**301 Moved Permanently**
- Resource moved forever
- Update your bookmarks!

```http
HTTP/1.1 301 Moved Permanently
Location: https://newsite.com/api/users
```

**302 Found (Temporary Redirect)**
- Resource temporarily at different URL

```http
HTTP/1.1 302 Found
Location: https://temporary.com/api/users
```

**304 Not Modified**
- Cached version is still valid
- Saves bandwidth
- Used with `If-None-Match` header

```http
HTTP/1.1 304 Not Modified
ETag: "v1.23"
```

### 4xx - Client Errors

**400 Bad Request**
- Request is malformed
- Invalid JSON, missing required fields, etc.

```http
HTTP/1.1 400 Bad Request
Content-Type: application/json

{
  "error": "Invalid JSON: Unexpected token < at position 0"
}
```

**401 Unauthorized**
- Not authenticated
- Missing or invalid token

```http
HTTP/1.1 401 Unauthorized
WWW-Authenticate: Bearer realm="api"

{
  "error": "Missing or invalid authentication token"
}
```

**403 Forbidden**
- Authenticated but not authorized
- You're logged in, but you don't have permission

```http
HTTP/1.1 403 Forbidden

{
  "error": "You don't have permission to delete this user"
}
```

**404 Not Found**
- Resource doesn't exist

```http
HTTP/1.1 404 Not Found

{
  "error": "User 999 not found"
}
```

**405 Method Not Allowed**
- HTTP method not supported for this resource

```http
HTTP/1.1 405 Method Not Allowed
Allow: GET, POST

{
  "error": "DELETE is not allowed on this resource"
}
```

**409 Conflict**
- Request conflicts with current state
- E.g., trying to create user with email that already exists

```http
HTTP/1.1 409 Conflict

{
  "error": "User with email john@example.com already exists"
}
```

**422 Unprocessable Entity**
- Request is well-formed but contains semantic errors
- Used for validation errors

```http
HTTP/1.1 422 Unprocessable Entity

{
  "error": "Validation failed",
  "details": {
    "email": "Invalid email format",
    "age": "Must be at least 18"
  }
}
```

**429 Too Many Requests**
- Rate limit exceeded
- Try again later

```http
HTTP/1.1 429 Too Many Requests
Retry-After: 60

{
  "error": "Rate limit exceeded. Try again in 60 seconds"
}
```

### 5xx - Server Errors

**500 Internal Server Error**
- Generic server error
- Something broke on the server

```http
HTTP/1.1 500 Internal Server Error

{
  "error": "An unexpected error occurred"
}
```

**502 Bad Gateway**
- Server is a proxy and got an invalid response from upstream

```http
HTTP/1.1 502 Bad Gateway

{
  "error": "Upstream server returned invalid response"
}
```

**503 Service Unavailable**
- Server is temporarily unavailable
- Maintenance, overloaded, etc.

```http
HTTP/1.1 503 Service Unavailable
Retry-After: 3600

{
  "error": "Service temporarily unavailable"
}
```

**504 Gateway Timeout**
- Proxy didn't receive timely response from upstream

```http
HTTP/1.1 504 Gateway Timeout

{
  "error": "Upstream server did not respond in time"
}
```

---

## 1.6 HTTP Headers Explained

Headers are metadata about the request or response. They're key-value pairs.

### Common Request Headers

**Host** (Required in HTTP/1.1)
```http
Host: api.example.com
```
- Which domain you're requesting
- Allows one server to host multiple domains

**User-Agent**
```http
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/96.0.4664.110
```
- Identifies your client (browser, app, etc.)
- Helps servers optimize responses

**Accept**
```http
Accept: application/json
Accept: text/html,application/xml;q=0.9,*/*;q=0.8
```
- Preferred response format
- Can specify multiple with quality values (`q`)

**Accept-Language**
```http
Accept-Language: en-US,en;q=0.9,es;q=0.8
```
- Preferred language
- Server can return localized content

**Accept-Encoding**
```http
Accept-Encoding: gzip, deflate, br
```
- Supported compression algorithms
- Server compresses response to save bandwidth

**Authorization**
```http
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
Authorization: Basic dXNlcm5hbWU6cGFzc3dvcmQ=
```
- Your credentials
- Types: Bearer (token), Basic (username:password), API Key

**Content-Type** (for POST/PUT/PATCH)
```http
Content-Type: application/json
Content-Type: application/x-www-form-urlencoded
Content-Type: multipart/form-data
```
- Format of request body

**Content-Length**
```http
Content-Length: 256
```
- Size of request body in bytes

**Cookie**
```http
Cookie: sessionid=abc123; user_pref=dark_mode
```
- Sends cookies to server

**Referer** (sic - misspelled in spec!)
```http
Referer: https://example.com/page1
```
- Which page you came from

**X-Request-ID** (Custom)
```http
X-Request-ID: 7f3e9a2b-4c1d-4e8f-9b3a
```
- For tracing requests through systems

### Common Response Headers

**Content-Type**
```http
Content-Type: application/json; charset=utf-8
```
- Format of response body

**Content-Length**
```http
Content-Length: 1024
```
- Size of response body in bytes

**Date**
```http
Date: Tue, 29 Oct 2025 12:00:00 GMT
```
- When response was generated

**Server**
```http
Server: nginx/1.18.0
```
- Server software
- Often hidden in production for security

**Set-Cookie**
```http
Set-Cookie: sessionid=abc123; HttpOnly; Secure; SameSite=Strict
```
- Tells browser to save a cookie
- `HttpOnly`: JavaScript can't access
- `Secure`: Only over HTTPS
- `SameSite`: CSRF protection

**Location**
```http
Location: /api/users/123
```
- URL of newly created resource (with 201)
- Redirect URL (with 3xx)

**Cache-Control**
```http
Cache-Control: public, max-age=3600
Cache-Control: no-cache
Cache-Control: no-store
```
- Caching directives
- We'll cover this in depth in section 1.8

**ETag**
```http
ETag: "33a64df551425fcc55e4d42a148795d9f25f89d4"
```
- Resource version identifier
- Used for caching validation

**Last-Modified**
```http
Last-Modified: Tue, 29 Oct 2025 07:00:00 GMT
```
- When resource was last changed

**Access-Control-Allow-Origin** (CORS)
```http
Access-Control-Allow-Origin: *
Access-Control-Allow-Origin: https://myapp.com
```
- Which origins can access this resource
- We'll cover CORS in section 1.9

**X-RateLimit-*** (Custom)
```http
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 99
X-RateLimit-Reset: 1635508800
```
- Rate limit information

---

## 1.7 HTTPS and Security

### HTTP vs HTTPS

**HTTP = Plain Text**
```
Client → "Hello, give me /users" → Server
         ↓ (Everyone can see this!)
         "john@example.com password123"
```

**HTTPS = Encrypted**
```
Client → "Jf93jfKS9fjw..." → Server
         ↓ (Encrypted! No one can read it)
         Decrypts to: "john@example.com password123"
```

### How HTTPS Works

**HTTPS = HTTP + TLS (Transport Layer Security)**

#### The TLS Handshake (Simplified)

```
1. Client: "Hello! Let's use HTTPS"
   → Sends supported encryption algorithms

2. Server: "Hello! Here's my certificate"
   → Sends SSL/TLS certificate (contains public key)

3. Client: *Verifies certificate with Certificate Authority*
   → Checks if certificate is valid and trusted

4. Client: *Generates session key*
   → Encrypts session key with server's public key
   → Sends to server

5. Server: *Decrypts session key with private key*
   → Now both have the same session key

6. Both: Use session key to encrypt all communication
```

### What HTTPS Provides

1. **Encryption**: Data is scrambled
   - Eavesdroppers see gibberish

2. **Authentication**: Verify server identity
   - You know you're talking to the real server

3. **Integrity**: Data can't be modified
   - Tampering is detected

### HTTPS in Practice

**Always use HTTPS for:**
- ✅ Login pages
- ✅ Payment information
- ✅ Personal data
- ✅ API calls with sensitive data

**HTTP might be OK for:**
- ⚠️ Public static content
- ⚠️ Non-sensitive public APIs
- ⚠️ Local development

### HTTPS in Python

```python
import requests

# HTTPS request (default verifies certificate)
response = requests.get('https://api.example.com/users')

# Disable certificate verification (DON'T DO IN PRODUCTION!)
response = requests.get('https://api.example.com/users', verify=False)

# Use custom CA bundle
response = requests.get('https://api.example.com/users', verify='/path/to/ca-bundle.crt')
```

---

## 1.8 HTTP Caching

Caching saves bandwidth and speeds up responses. The server tells the client: "You can reuse this response for X seconds."

### Cache-Control Header

**Public caching:**
```http
Cache-Control: public, max-age=3600
```
- Anyone can cache (CDNs, proxies, browsers)
- Cache for 3600 seconds (1 hour)

**Private caching:**
```http
Cache-Control: private, max-age=300
```
- Only user's browser can cache
- Cache for 300 seconds (5 minutes)

**No caching:**
```http
Cache-Control: no-cache
```
- Must revalidate with server before using

**Never cache:**
```http
Cache-Control: no-store
```
- Don't cache at all (sensitive data)

### ETag (Entity Tag)

Server sends a version identifier:

```http
HTTP/1.1 200 OK
ETag: "v1.23"
Content-Type: application/json

{"user_id": "123", "name": "John"}
```

Next request, client sends:

```http
GET /api/users/123 HTTP/1.1
If-None-Match: "v1.23"
```

If not modified:

```http
HTTP/1.1 304 Not Modified
ETag: "v1.23"
```
(No body! Saves bandwidth)

If modified:

```http
HTTP/1.1 200 OK
ETag: "v2.45"

{"user_id": "123", "name": "John Smith"}
```

### Last-Modified

Server sends last modification time:

```http
HTTP/1.1 200 OK
Last-Modified: Tue, 29 Oct 2025 07:00:00 GMT

{"user_id": "123", "name": "John"}
```

Next request:

```http
GET /api/users/123 HTTP/1.1
If-Modified-Since: Tue, 29 Oct 2025 07:00:00 GMT
```

Response:

```http
HTTP/1.1 304 Not Modified
```

---

## 1.9 CORS (Cross-Origin Resource Sharing)

### The Same-Origin Policy Problem

Your React app runs at: `https://myapp.com`  
Your API runs at: `https://api.example.com`

By default, browsers **block** the API call for security!

**Same Origin:** ✅ `https://myapp.com` → `https://myapp.com/api`  
**Different Origin:** ❌ `https://myapp.com` → `https://api.example.com`

### What Makes Origins Different?

Different if ANY of these differ:
- Protocol: `http` vs `https`
- Domain: `myapp.com` vs `api.example.com`
- Port: `:3000` vs `:8000`

### The CORS Solution

Server must explicitly allow cross-origin requests:

```http
HTTP/1.1 200 OK
Access-Control-Allow-Origin: https://myapp.com
Access-Control-Allow-Methods: GET, POST, PUT, DELETE
Access-Control-Allow-Headers: Content-Type, Authorization
```

### Simple vs Preflight Requests

**Simple Requests** (no preflight):
- Methods: GET, HEAD, POST
- Only simple headers
- Content-Type: `application/x-www-form-urlencoded`, `multipart/form-data`, `text/plain`

**Preflight Requests** (complex requests):
- Methods: PUT, DELETE, PATCH
- Custom headers (like `Authorization`)
- Content-Type: `application/json`

#### Preflight Flow

```
1. Browser sends OPTIONS request first:
OPTIONS /api/users HTTP/1.1
Origin: https://myapp.com
Access-Control-Request-Method: POST
Access-Control-Request-Headers: Content-Type, Authorization

2. Server responds with allowed origins/methods:
HTTP/1.1 204 No Content
Access-Control-Allow-Origin: https://myapp.com
Access-Control-Allow-Methods: POST
Access-Control-Allow-Headers: Content-Type, Authorization
Access-Control-Max-Age: 86400

3. Browser makes actual POST request:
POST /api/users HTTP/1.1
Origin: https://myapp.com
...
```

### CORS in FastAPI

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://myapp.com"],  # Specific origin
    # allow_origins=["*"],  # Allow all (DON'T USE IN PRODUCTION!)
    allow_credentials=True,
    allow_methods=["*"],  # All methods
    allow_headers=["*"],  # All headers
)
```

---

## 1.10 HTTP/1.1 vs HTTP/2 vs HTTP/3

### HTTP/1.1 (1997)

**How it works:**
- Text-based protocol
- One request per TCP connection
- Or use persistent connections (keep-alive)

**Problems:**
- Head-of-line blocking (requests wait in line)
- Repeated headers (wasteful)
- No prioritization

### HTTP/2 (2015)

**Improvements:**
- Binary protocol (not text)
- Multiplexing (multiple requests on one connection)
- Header compression (HPACK)
- Server push (server sends resources before asked)
- Stream prioritization

**Still uses TCP**

### HTTP/3 (2020)

**Revolutionary changes:**
- Uses QUIC (not TCP)
- QUIC runs on UDP
- Built-in encryption
- No head-of-line blocking at all
- Faster connection establishment
- Better on mobile (handles network changes)

### Comparison

| Feature | HTTP/1.1 | HTTP/2 | HTTP/3 |
|---------|----------|---------|---------|
| Protocol | Text | Binary | Binary |
| Transport | TCP | TCP | QUIC (UDP) |
| Multiplexing | ❌ | ✅ | ✅ |
| Header Compression | ❌ | ✅ | ✅ |
| Server Push | ❌ | ✅ | ✅ |
| Encryption | Optional | Optional | Built-in |
| Speed | Slow | Fast | Fastest |

**Good news:** As a developer, you rarely need to worry about this! HTTP/2 and HTTP/3 are backwards compatible. Your code works the same.

---

## 1.11 Hands-On Practice Projects

### Project 1.1: HTTP Request/Response Logger

Build a tool that logs all parts of an HTTP transaction:

```python
import requests
import json

def log_http_transaction(method, url, **kwargs):
    """
    Make HTTP request and log all details
    """
    print("="*60)
    print(f"REQUEST: {method} {url}")
    print("="*60)
    
    # Log request details
    if 'headers' in kwargs:
        print("\nRequest Headers:")
        for key, value in kwargs['headers'].items():
            print(f"  {key}: {value}")
    
    if 'json' in kwargs:
        print("\nRequest Body:")
        print(json.dumps(kwargs['json'], indent=2))
    
    # Make request
    response = requests.request(method, url, **kwargs)
    
    # Log response details
    print("\n" + "="*60)
    print(f"RESPONSE: {response.status_code} {response.reason}")
    print("="*60)
    
    print("\nResponse Headers:")
    for key, value in response.headers.items():
        print(f"  {key}: {value}")
    
    print("\nResponse Body:")
    try:
        print(json.dumps(response.json(), indent=2))
    except:
        print(response.text)
    
    print("\n" + "="*60)
    
    return response

# Test it
log_http_transaction('GET', 'https://jsonplaceholder.typicode.com/users/1')
```

### Project 1.2: Simple HTTP Server

Build an HTTP server that handles GET and POST:

```python
from http.server import HTTPServer, BaseHTTPRequestHandler
import json

class MyHandler(BaseHTTPRequestHandler):
    # In-memory database
    data = {}
    
    def do_GET(self):
        """Handle GET requests"""
        if self.path == '/data':
            # Return all data
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(self.data).encode())
        
        elif self.path.startswith('/data/'):
            # Return specific item
            key = self.path.split('/')[-1]
            if key in self.data:
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(self.data[key]).encode())
            else:
                self.send_response(404)
                self.end_headers()
                self.wfile.write(b'Not found')
        
        else:
            self.send_response(404)
            self.end_headers()
    
    def do_POST(self):
        """Handle POST requests"""
        if self.path == '/data':
            # Read request body
            content_length = int(self.headers['Content-Length'])
            body = self.rfile.read(content_length)
            data = json.loads(body)
            
            # Generate ID
            item_id = str(len(self.data) + 1)
            self.data[item_id] = data
            
            # Send response
            self.send_response(201)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Location', f'/data/{item_id}')
            self.end_headers()
            response = {'id': item_id, **data}
            self.wfile.write(json.dumps(response).encode())
        else:
            self.send_response(404)
            self.end_headers()

# Run server
server = HTTPServer(('localhost', 8000), MyHandler)
print("Server running on http://localhost:8000")
server.serve_forever()
```

### Project 1.3: HTTP Client with Retry Logic

```python
import requests
import time
from typing import Optional

def http_request_with_retry(
    method: str,
    url: str,
    max_retries: int = 3,
    backoff_factor: float = 1.0,
    **kwargs
) -> Optional[requests.Response]:
    """
    Make HTTP request with exponential backoff retry
    
    Args:
        method: HTTP method
        url: URL to request
        max_retries: Maximum number of retries
        backoff_factor: Multiplier for wait time
        **kwargs: Additional arguments for requests
    """
    for attempt in range(max_retries + 1):
        try:
            response = requests.request(method, url, **kwargs, timeout=10)
            
            # Retry on server errors (5xx)
            if response.status_code >= 500:
                if attempt < max_retries:
                    wait_time = backoff_factor * (2 ** attempt)
                    print(f"Server error {response.status_code}, retrying in {wait_time}s...")
                    time.sleep(wait_time)
                    continue
            
            # Retry on rate limit (429)
            elif response.status_code == 429:
                retry_after = int(response.headers.get('Retry-After', 60))
                if attempt < max_retries:
                    print(f"Rate limited, retrying in {retry_after}s...")
                    time.sleep(retry_after)
                    continue
            
            return response
        
        except requests.exceptions.Timeout:
            if attempt < max_retries:
                wait_time = backoff_factor * (2 ** attempt)
                print(f"Timeout, retrying in {wait_time}s...")
                time.sleep(wait_time)
                continue
        
        except requests.exceptions.ConnectionError:
            if attempt < max_retries:
                wait_time = backoff_factor * (2 ** attempt)
                print(f"Connection error, retrying in {wait_time}s...")
                time.sleep(wait_time)
                continue
    
    return None

# Test it
response = http_request_with_retry('GET', 'https://api.example.com/data')
if response:
    print(f"Success: {response.status_code}")
else:
    print("Failed after all retries")
```

### Project 1.4: HTTP Cache Implementation

```python
import requests
import hashlib
import json
import time
from typing import Optional, Dict

class SimpleHTTPCache:
    def __init__(self, max_age: int = 300):
        self.cache: Dict = {}
        self.max_age = max_age  # Default 5 minutes
    
    def _generate_key(self, method: str, url: str) -> str:
        """Generate cache key from method and URL"""
        combined = f"{method}:{url}"
        return hashlib.md5(combined.encode()).hexdigest()
    
    def get(self, method: str, url: str) -> Optional[Dict]:
        """Get cached response if valid"""
        key = self._generate_key(method, url)
        
        if key in self.cache:
            cached = self.cache[key]
            age = time.time() - cached['timestamp']
            
            if age < self.max_age:
                print(f"Cache HIT (age: {int(age)}s)")
                return cached['response']
            else:
                print("Cache EXPIRED")
                del self.cache[key]
        
        print("Cache MISS")
        return None
    
    def set(self, method: str, url: str, response_data: Dict):
        """Store response in cache"""
        key = self._generate_key(method, url)
        self.cache[key] = {
            'timestamp': time.time(),
            'response': response_data
        }
        print("Cached response")
    
    def clear(self):
        """Clear all cache"""
        self.cache = {}
        print("Cache cleared")

# Usage
cache = SimpleHTTPCache(max_age=60)  # 60 second cache

def cached_get(url: str):
    # Check cache first
    cached = cache.get('GET', url)
    if cached:
        return cached
    
    # Make request
    response = requests.get(url)
    data = response.json()
    
    # Store in cache
    cache.set('GET', url, data)
    
    return data

# Test
data1 = cached_get('https://jsonplaceholder.typicode.com/users/1')
time.sleep(2)
data2 = cached_get('https://jsonplaceholder.typicode.com/users/1')  # Cache hit!
```

### Project 1.5: Build a CORS Proxy

```python
from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

@app.route('/proxy', methods=['GET', 'POST', 'PUT', 'DELETE'])
def proxy():
    """
    Proxy endpoint that adds CORS headers
    Usage: /proxy?url=https://api.example.com/data
    """
    # Get target URL from query parameter
    target_url = request.args.get('url')
    
    if not target_url:
        return jsonify({'error': 'Missing url parameter'}), 400
    
    # Forward request to target URL
    try:
        response = requests.request(
            method=request.method,
            url=target_url,
            headers={k: v for k, v in request.headers if k != 'Host'},
            data=request.get_data(),
            params=request.args
        )
        
        # Create response with CORS headers
        cors_response = jsonify(response.json() if response.content else {})
        cors_response.status_code = response.status_code
        
        # Add CORS headers
        cors_response.headers['Access-Control-Allow-Origin'] = '*'
        cors_response.headers['Access-Control-Allow-Methods'] = 'GET, POST, PUT, DELETE'
        cors_response.headers['Access-Control-Allow-Headers'] = 'Content-Type, Authorization'
        
        return cors_response
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(port=5000)
```

---

## 1.12 Exercises

### Exercise 1.1: HTTP Method Selection

For each scenario, choose the appropriate HTTP method:

1. Retrieve a list of all products
2. Create a new customer account
3. Update a user's email address only
4. Replace all information for a product
5. Remove a blog post
6. Check if a file exists without downloading it
7. Find out what methods are supported on an endpoint

<details>
<summary>Answers</summary>

1. GET
2. POST
3. PATCH
4. PUT
5. DELETE
6. HEAD
7. OPTIONS
</details>

### Exercise 1.2: Status Code Practice

What status code should be returned for each scenario?

1. User successfully logs in
2. User tries to delete a post they don't own
3. Server's database connection fails
4. User creates a new blog post
5. Requested user ID doesn't exist
6. User sends invalid JSON
7. API rate limit exceeded
8. File hasn't changed since last request

<details>
<summary>Answers</summary>

1. 200 OK
2. 403 Forbidden
3. 500 Internal Server Error or 503 Service Unavailable
4. 201 Created
5. 404 Not Found
6. 400 Bad Request
7. 429 Too Many Requests
8. 304 Not Modified
</details>

### Exercise 1.3: Build a Python HTTP Client

Create a Python script that:
- Makes a GET request to `https://jsonplaceholder.typicode.com/users`
- Prints the status code
- Prints all response headers
- Prints the first 3 users

<details>
<summary>Solution</summary>

```python
import requests
import json

# Make request
response = requests.get('https://jsonplaceholder.typicode.com/users')

# Print status code
print(f"Status Code: {response.status_code}")

# Print headers
print("\nResponse Headers:")
for key, value in response.headers.items():
    print(f"  {key}: {value}")

# Print first 3 users
users = response.json()
print("\nFirst 3 Users:")
for user in users[:3]:
    print(json.dumps(user, indent=2))
```
</details>

### Exercise 1.4: Header Analysis

Given this HTTP request, answer:

```http
POST /api/v1/auth/login HTTP/1.1
Host: api.phtn.ai
Content-Type: application/json
Content-Length: 67
User-Agent: PostmanRuntime/7.29.2
Accept: */*
X-Correlation-ID: abc-123-def-456

{
  "email": "admin@phtn.ai",
  "password": "SecurePass123!"
}
```

1. What is the HTTP method?
2. What is the endpoint path?
3. What format is the body in?
4. How many bytes is the body?
5. What custom header is included?
6. Is this HTTPS or HTTP?

<details>
<summary>Answers</summary>

1. POST
2. /api/v1/auth/login
3. JSON (application/json)
4. 67 bytes
5. X-Correlation-ID
6. Cannot determine from this alone (scheme not in path), but should be HTTPS for login!
</details>

### Exercise 1.5: Implement Caching Logic

Complete this function:

```python
def should_use_cache(cache_control: str, age_seconds: int) -> bool:
    """
    Determine if cached response should be used
    
    Args:
        cache_control: Cache-Control header value
        age_seconds: How old the cached response is
    
    Returns:
        True if cache should be used, False otherwise
    """
    # TODO: Implement this
    pass

# Test cases
assert should_use_cache("max-age=300", 100) == True
assert should_use_cache("max-age=300", 400) == False
assert should_use_cache("no-cache", 10) == False
assert should_use_cache("no-store", 10) == False
```

<details>
<summary>Solution</summary>

```python
def should_use_cache(cache_control: str, age_seconds: int) -> bool:
    """
    Determine if cached response should be used
    """
    # Don't use cache if no-cache or no-store
    if 'no-cache' in cache_control or 'no-store' in cache_control:
        return False
    
    # Extract max-age value
    if 'max-age=' in cache_control:
        # Find max-age value
        parts = cache_control.split('max-age=')
        if len(parts) > 1:
            max_age_str = parts[1].split(',')[0].strip()
            try:
                max_age = int(max_age_str)
                return age_seconds < max_age
            except ValueError:
                return False
    
    return False
```
</details>

---

## 1.13 Common Mistakes to Avoid

### Mistake 1: Using POST for Read Operations

❌ **Wrong:**
```python
response = requests.post('/api/users/search', json={'role': 'admin'})
```

✅ **Correct:**
```python
response = requests.get('/api/users', params={'role': 'admin'})
```

### Mistake 2: Ignoring Status Codes

❌ **Wrong:**
```python
response = requests.get('/api/users/999')
data = response.json()  # Might crash if 404!
```

✅ **Correct:**
```python
response = requests.get('/api/users/999')
if response.status_code == 200:
    data = response.json()
elif response.status_code == 404:
    print("User not found")
else:
    print(f"Error: {response.status_code}")
```

### Mistake 3: Not Setting Timeouts

❌ **Wrong:**
```python
response = requests.get('https://slow-api.com')  # Might hang forever
```

✅ **Correct:**
```python
response = requests.get('https://slow-api.com', timeout=10)
```

### Mistake 4: Sending Passwords Over HTTP

❌ **NEVER:**
```python
requests.post('http://api.example.com/login', json={
    'email': 'user@example.com',
    'password': 'secret123'
})
```

✅ **Always:**
```python
requests.post('https://api.example.com/login', json={
    'email': 'user@example.com',
    'password': 'secret123'
})
```

### Mistake 5: Not Handling Exceptions

❌ **Wrong:**
```python
response = requests.get('https://api.example.com')  # Might throw exception
```

✅ **Correct:**
```python
try:
    response = requests.get('https://api.example.com', timeout=10)
    response.raise_for_status()  # Raises exception for 4xx/5xx
except requests.exceptions.Timeout:
    print("Request timed out")
except requests.exceptions.ConnectionError:
    print("Connection failed")
except requests.exceptions.HTTPError as e:
    print(f"HTTP error: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

---

## 1.14 Key Takeaways

✅ **HTTP is request-response** - Client asks, server answers  
✅ **HTTP methods define actions** - GET (read), POST (create), PUT (replace), PATCH (update), DELETE (remove)  
✅ **Status codes indicate results** - 2xx success, 3xx redirect, 4xx client error, 5xx server error  
✅ **Headers provide metadata** - Both requests and responses have headers  
✅ **HTTPS = HTTP + encryption** - Always use for sensitive data  
✅ **Caching saves bandwidth** - Use Cache-Control, ETag, and Last-Modified  
✅ **CORS enables cross-origin requests** - Server must explicitly allow  
✅ **HTTP/2 and HTTP/3 are faster** - But code works the same  

---

## What's Next?

In **Chapter 2: REST APIs**, you'll learn:
- What makes an API "RESTful"
- Resource-based URL design
- Best practices for API design
- Building REST APIs with FastAPI
- Versioning strategies

**Continue to:** `book/chapters/02_rest_apis.md`

---

**End of Chapter 1**

Total Pages: ~40
