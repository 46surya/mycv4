# TechOps API Troubleshooting Guide

## ❌ Issue: Internal Server Error (500)

You received:
```json
{
    "error": "Internal server error",
    "request_id": null,
    "timestamp": "2025-09-27T18:41:04Z"
}
```

---

## 🔍 Root Causes Identified & Fixed

### 1. ✅ **FIXED: LangWatch API Key Had Leading Space**
**File:** `config/development.env` line 52

**Before:**
```env
LANGWATCH_API_KEY= sk-lw-...  # ← Space after equals!
```

**After:**
```env
LANGWATCH_API_KEY=sk-lw-...  # ← No space
```

This was causing authentication failures with LangWatch API.

---

### 2. ✅ **FIXED: Better Error Handling Added**
**File:** `api/features/dashboard/techops.py`

Added comprehensive try-catch blocks with detailed logging to catch and report errors properly.

---

## 🛠️ Additional Potential Issues & Solutions

### Issue A: Redis Not Running

**Symptom:**
```
ConnectionRefusedError: [Errno 111] Connection refused
```

**Solution:**

**Windows:**
```powershell
# Check if Redis is installed
Get-Service redis*

# If not installed, install via Chocolatey
choco install redis-64

# Start Redis
Start-Service redis

# Or run Redis manually
redis-server
```

**Alternative - Use Docker:**
```powershell
docker run -d -p 6379:6379 redis:latest
```

---

### Issue B: LangWatch API Endpoint Not Reachable

**Check Connection:**
```powershell
# Test if LangWatch endpoint is reachable
Test-NetConnection -ComputerName az-langwatch.centralus.cloudapp.azure.com -Port 443
```

**If fails:**
1. Check VPN connection
2. Verify firewall settings
3. Confirm API endpoint URL is correct

---

### Issue C: Missing Environment Variables

**Verify all required env vars are loaded:**

```python
# Add this test endpoint temporarily
@router.get("/debug/env")
def debug_env():
    import os
    return {
        "LANGWATCH_API_KEY_exists": bool(os.getenv("LANGWATCH_API_KEY")),
        "LANGWATCH_ENDPOINT": os.getenv("LANGWATCH_ENDPOINT"),
        "REDIS_URL": os.getenv("REDIS_URL"),
        "ENVIRONMENT": os.getenv("ENVIRONMENT")
    }
```

Access: `http://127.0.0.1:8080/api/v1/debug/env`

---

## 🚀 How to Start the Server

### Step 1: Activate Virtual Environment
```powershell
cd C:\Users\balaji_b1\Documents\balaji_project\Techops\migrate_techopscode
.\env_techopsmigr\Scripts\Activate.ps1
```

### Step 2: Navigate to Project
```powershell
cd phtnai-middleware-core
```

### Step 3: Start Redis (if not running)
```powershell
# Check if running
Get-Process redis-server -ErrorAction SilentlyContinue

# If not, start it
redis-server
# Or
Start-Service redis
```

### Step 4: Start FastAPI Server
```powershell
python -m uvicorn main:app --host 127.0.0.1 --port 8080 --reload
```

### Step 5: Check Server is Running
```powershell
# In another terminal
curl http://127.0.0.1:8080/api/v1/health
```

---

## 📝 How to Test the TechOps Endpoint

### Option 1: Using PowerShell Script
```powershell
.\test_techops.ps1
```

### Option 2: Using HTTP File (in VS Code with REST Client extension)
Open: `test_techops_endpoints.http`
Click "Send Request" above the request

### Option 3: Using cURL
```powershell
curl -X POST "http://127.0.0.1:8080/api/v1/dashboard/techOps" `
  -H "Content-Type: application/json" `
  -d '{
    "agents": "All Agents",
    "startDate": 1729155600,
    "endDate": 1729242000,
    "dateRange": "Last 24 Hours",
    "dataView": "model"
  }'
```

### Option 4: Using PowerShell Invoke-RestMethod
```powershell
$body = @{
    agents = "All Agents"
    startDate = 1729155600
    endDate = 1729242000
    dateRange = "Last 24 Hours"
    dataView = "model"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://127.0.0.1:8080/api/v1/dashboard/techOps" `
  -Method Post `
  -ContentType "application/json" `
  -Body $body
```

---

## 📊 Expected Response

### Success Response:
```json
{
  "status": "success",
  "statuscode": 200,
  "message": "Data found",
  "dashboarddata": {
    "cards": [
      {
        "totalRequests": {
          "value": 1234,
          "title": "Total Requests",
          "icon": "bi-activity",
          "description": "Last 24 Hours"
        },
        "successRate": {
          "value": "97.2%",
          "title": "Success Rate",
          "icon": "bi-check2-circle",
          "description": "1200 successful / 34 failed"
        },
        "avgLatency": {
          "value": "1.42s",
          "title": "Avg. Latency",
          "icon": "bi-clock-history",
          "description": "Average response time"
        }
      }
    ]
  }
}
```

---

## 🔍 Check Server Logs

Look for these log messages:

### ✅ Success Logs:
```
INFO: 📥 Received request: agents=All Agents, dateRange=Last 24 Hours
INFO: 📅 Timestamps: startDate=1729155600, endDate=1729242000
INFO: 📄 Fetching page at offset 0, pageSize 100
INFO: 📊 Fetched 50 traces. Total so far: 50
INFO: ✅ Successfully generated metrics response
```

### ❌ Error Logs to Watch For:
```
ERROR: ❌ get_trace_metrics_detail returned None
ERROR: ❌ No trace_stats in result
ERROR: ❌ Unexpected error in get_dashboard_metrics
ERROR: ConnectionRefusedError  # Redis not running
ERROR: 401 Unauthorized  # LangWatch API key issue
ERROR: requests.exceptions.ConnectionError  # Network/VPN issue
```

---

## 🐛 Debug Checklist

- [ ] Server is running on port 8080
- [ ] Redis is running on port 6379
- [ ] LANGWATCH_API_KEY has no leading/trailing spaces
- [ ] LangWatch endpoint is reachable
- [ ] Virtual environment is activated
- [ ] All dependencies are installed (`pip install -r requirements.txt`)
- [ ] Database connection warning is expected (app still runs)
- [ ] Check logs in `logs/` directory for detailed errors

---

## 📞 Quick Fixes

### "Module not found" errors:
```powershell
pip install -r requirements.txt
pip install redis asyncpg uvicorn fastapi
```

### "Port already in use":
```powershell
# Find process using port 8080
netstat -ano | findstr :8080

# Kill the process (replace PID)
taskkill /PID <PID> /F

# Or use different port
python -m uvicorn main:app --host 127.0.0.1 --port 8081 --reload
```

### Restart Everything:
```powershell
# Stop all
taskkill /F /IM python.exe
taskkill /F /IM redis-server.exe

# Start Redis
redis-server

# Start app
cd phtnai-middleware-core
python -m uvicorn main:app --host 127.0.0.1 --port 8080 --reload
```

---

## ✅ Fixes Applied

1. ✅ Removed leading space from `LANGWATCH_API_KEY`
2. ✅ Added detailed error logging to techops endpoint
3. ✅ Made database connection optional (app runs without DB)
4. ✅ Added proper exception handling
5. ✅ Created test files for easy API testing

**Your API should now work!** 🎉


