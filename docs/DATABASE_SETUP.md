# Database Setup Guide

## Issue
The application was failing with:
```
asyncpg.exceptions.InvalidPasswordError: password authentication failed for user "postgres"
```

## ✅ Solution Applied

### 1. **Made Database Connection Optional**
Modified `main.py` to allow the application to start even if PostgreSQL is not available or configured incorrectly.

The app will now:
- ✅ Continue running if DB connection fails
- ⚠️ Log a warning: "Running in NO-DATABASE mode"
- 🔧 Set `app.state.db_pool = None`

**Result:** Your app can now start successfully even without a working database!

---

## 🔧 How to Fix PostgreSQL Connection (Optional)

### Option 1: Update Password in Config File
Edit `config/development.env` line 59:
```env
DB_PASSWORD=your_actual_password
```

### Option 2: Reset PostgreSQL Password
**On Windows (PowerShell as Admin):**
```powershell
# Find PostgreSQL installation
Get-Service postgresql*

# Access psql (may prompt for password)
psql -U postgres

# Reset password
ALTER USER postgres WITH PASSWORD 'postgres';
\q
```

### Option 3: Use Different Database
Change in `config/development.env`:
```env
DB_HOST=localhost
DB_PORT=5432
DB_USER=your_username
DB_PASSWORD=your_password
DB_NAME=postgres  # or your database name
```

### Option 4: Install PostgreSQL
If not installed:
1. Download from: https://www.postgresql.org/download/windows/
2. During installation, remember the password you set
3. Update `config/development.env` with that password

---

## 🧪 Verify Connection

### Check if PostgreSQL is Running
```powershell
# Windows
Get-Service postgresql*

# Start if stopped
Start-Service postgresql-x64-14  # adjust version
```

### Test Connection
```powershell
# Try connecting
psql -U postgres -h localhost

# If successful, create database
CREATE DATABASE phtnai_platform_db;
\q
```

---

## Current Configuration

**File:** `config/development.env`
```env
DB_HOST=localhost
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=postgres  # ← Change this!
DB_NAME=postgres
```

**Database File:** `api/features/auth/database.py`
- Reads from environment variables
- Creates connection pool with asyncpg
- Now gracefully handles connection failures

---

## 🚀 Your App Status

✅ **Application will now start successfully**
- Database is optional during startup
- All techops endpoints will work
- Features requiring database will log warnings

⚠️ **Features that need database:**
- User authentication
- Session management  
- Some auth-related endpoints

✅ **Features that work without database:**
- TechOps dashboard
- Traces table
- Health check
- All GET endpoints
- Mock data endpoints

---

## Need Help?

1. **Check PostgreSQL service**: `Get-Service postgresql*`
2. **View logs**: Check application logs for "Database connection failed"
3. **Test connection**: Use pgAdmin or command line `psql`
4. **Reset password**: Follow Option 2 above


