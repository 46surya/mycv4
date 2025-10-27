#!/usr/bin/env python3
"""
🔍 Database Connection and Schema Diagnostic Script
Checks database connectivity, schema, and identifies issues with the phtnai_users table.
"""

import asyncio
import asyncpg
import os
from dotenv import load_dotenv
import sys
from typing import List, Dict, Any

async def test_database_connection():
    """Comprehensive database diagnostic test."""
    
    print("🔍 PHTN AI Database Diagnostic Tool")
    print("=" * 60)
    
    # Load development environment
    load_dotenv('config/development.env', override=True)
    
    # Database configuration
    db_config = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': int(os.getenv('DB_PORT', '5432')),
        'user': os.getenv('DB_USER', 'postgres'),
        'password': os.getenv('DB_PASSWORD', 'postgres'),
        'database': os.getenv('DB_NAME', 'phtnai_platform_db')
    }
    
    print("📋 Configuration:")
    print(f"   Host: {db_config['host']}:{db_config['port']}")
    print(f"   User: {db_config['user']}")
    print(f"   Database: {db_config['database']}")
    print("=" * 60)
    
    # Test 1: Check PostgreSQL connectivity
    print("\n🔌 Test 1: PostgreSQL Server Connectivity")
    try:
        # Try connecting to postgres database first
        postgres_config = db_config.copy()
        postgres_config['database'] = 'postgres'
        
        conn = await asyncpg.connect(**postgres_config)
        print("   ✅ PostgreSQL server is accessible")
        
        # Check if our target database exists
        db_exists = await conn.fetchval(
            "SELECT 1 FROM pg_database WHERE datname = $1", 
            db_config['database']
        )
        
        if db_exists:
            print(f"   ✅ Database '{db_config['database']}' exists")
        else:
            print(f"   ❌ Database '{db_config['database']}' does NOT exist")
            print(f"   💡 Solution: Create database or update DB_NAME in config/development.env")
            
            # List available databases
            databases = await conn.fetch("SELECT datname FROM pg_database WHERE datistemplate = false ORDER BY datname")
            print(f"   📋 Available databases:")
            for db in databases:
                print(f"      • {db['datname']}")
        
        await conn.close()
        
    except Exception as e:
        print(f"   ❌ PostgreSQL connection failed: {e}")
        print(f"   💡 Check if PostgreSQL is running and credentials are correct")
        return False
    
    # Test 2: Connect to target database
    print(f"\n🗄️ Test 2: Target Database Connection")
    try:
        conn = await asyncpg.connect(**db_config)
        print(f"   ✅ Connected to '{db_config['database']}'")
        
        # Test 3: Check table existence
        print(f"\n📊 Test 3: Table Schema Analysis")
        
        # Get all tables
        tables = await conn.fetch(
            "SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' ORDER BY table_name"
        )
        
        print(f"   📋 Found {len(tables)} tables:")
        table_names = [table['table_name'] for table in tables]
        
        if not tables:
            print("   ❌ No tables found in database")
            print("   💡 Database schema needs to be created")
        else:
            for table in tables[:15]:  # Show first 15 tables
                print(f"      • {table['table_name']}")
            if len(tables) > 15:
                print(f"      ... and {len(tables) - 15} more tables")
        
        # Test 4: Check specifically for phtnai_users table
        print(f"\n👥 Test 4: Users Table Analysis")
        
        if 'phtnai_users' in table_names:
            print("   ✅ phtnai_users table exists")
            
            # Check table structure
            columns = await conn.fetch(
                """
                SELECT column_name, data_type, is_nullable, column_default 
                FROM information_schema.columns 
                WHERE table_name = 'phtnai_users' 
                ORDER BY ordinal_position
                """
            )
            
            print(f"   📋 Table structure ({len(columns)} columns):")
            for col in columns[:10]:  # Show first 10 columns
                nullable = "NULL" if col['is_nullable'] == 'YES' else "NOT NULL"
                default = f" DEFAULT {col['column_default']}" if col['column_default'] else ""
                print(f"      • {col['column_name']}: {col['data_type']} {nullable}{default}")
            
            if len(columns) > 10:
                print(f"      ... and {len(columns) - 10} more columns")
            
            # Check for required columns
            required_columns = ['id', 'username', 'email', 'first_name', 'last_name', 'status', 'is_deleted']
            column_names = [col['column_name'] for col in columns]
            
            print(f"\n   🔍 Required columns check:")
            for req_col in required_columns:
                if req_col in column_names:
                    print(f"      ✅ {req_col}")
                else:
                    print(f"      ❌ {req_col} - MISSING")
            
            # Check for data
            user_count = await conn.fetchval("SELECT COUNT(*) FROM phtnai_users")
            print(f"\n   📊 Data: {user_count} users in table")
            
            if user_count > 0:
                # Show sample users
                sample_users = await conn.fetch(
                    "SELECT username, email, first_name, last_name, status FROM phtnai_users LIMIT 5"
                )
                print(f"   👥 Sample users:")
                for user in sample_users:
                    print(f"      • {user['username']} ({user['email']}) - {user['status']}")
                
                # Check for superadmin specifically
                superadmin = await conn.fetchrow(
                    "SELECT username, email, status FROM phtnai_users WHERE username = 'superadmin' OR email = 'superadmin@phtn.ai'"
                )
                
                if superadmin:
                    print(f"\n   👑 Superadmin found:")
                    print(f"      • Username: {superadmin['username']}")
                    print(f"      • Email: {superadmin['email']}")
                    print(f"      • Status: {superadmin['status']}")
                else:
                    print(f"\n   ❌ Superadmin user not found")
                    print(f"   💡 Need to create superadmin user")
            else:
                print(f"   ❌ No users in table")
                print(f"   💡 Need to populate with seed data")
                
        else:
            print("   ❌ phtnai_users table does NOT exist")
            print("   💡 Database schema needs to be created")
            
            # Check for similar table names
            user_like_tables = [t for t in table_names if 'user' in t.lower()]
            if user_like_tables:
                print(f"   🔍 Found similar tables:")
                for table in user_like_tables:
                    print(f"      • {table}")
        
        # Test 5: Check related tables
        print(f"\n🔗 Test 5: Related Tables Check")
        related_tables = [
            'phtnai_tenant_group', 'phtnai_tenant', 'phtnai_domain', 
            'phtnai_team', 'phtnai_roles', 'phtnai_users_roles'
        ]
        
        for table in related_tables:
            if table in table_names:
                count = await conn.fetchval(f"SELECT COUNT(*) FROM {table}")
                print(f"   ✅ {table} ({count} records)")
            else:
                print(f"   ❌ {table} - MISSING")
        
        await conn.close()
        
        # Test 6: Test the actual authentication function
        print(f"\n🔐 Test 6: Authentication Function Test")
        try:
            # Import and test the actual database function
            sys.path.append('.')
            from api.features.auth.database import get_db_connection
            
            auth_conn = await get_db_connection()
            print("   ✅ get_db_connection() works")
            
            # Test the actual query from login
            try:
                user_record = await auth_conn.fetchrow(
                    """
                    SELECT 
                        u.id, 
                        u.email, 
                        u.first_name || ' ' || u.last_name as full_name, 
                        u.user_type,
                        u.status
                    FROM phtnai_users u
                    WHERE (u.email = $1 OR u.username = $1) 
                        AND u.status = 'ACTIVE' 
                        AND u.is_deleted = FALSE
                    LIMIT 1
                    """,
                    'superadmin'
                )
                
                if user_record:
                    print(f"   ✅ Login query works - found user: {user_record['full_name']}")
                else:
                    print(f"   ⚠️ Login query works but no active user 'superadmin' found")
                    
            except Exception as query_error:
                print(f"   ❌ Login query failed: {query_error}")
                
            await auth_conn.close()
            
        except Exception as auth_error:
            print(f"   ❌ Authentication function test failed: {auth_error}")
        
    except Exception as e:
        print(f"   ❌ Database connection failed: {e}")
        return False
    
    print(f"\n" + "=" * 60)
    print("🎯 DIAGNOSTIC SUMMARY")
    print("=" * 60)
    
    if 'phtnai_users' in table_names:
        print("✅ Database and tables exist")
        print("💡 Check user data and authentication logic")
    else:
        print("❌ Missing database schema")
        print("💡 Run database setup script to create tables")
    
    return True

if __name__ == "__main__":
    asyncio.run(test_database_connection())
