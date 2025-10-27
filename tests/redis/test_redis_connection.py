#!/usr/bin/env python3
"""
Test script to verify Redis connection with REDIS_URL support
Run this to test your Redis configuration before deploying
"""

import os
import sys
import asyncio
from dotenv import load_dotenv

# Add the project root to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def parse_redis_url(redis_url: str = None):
    """
    Parse REDIS_URL to extract connection parameters
    Supports formats like:
    - redis://localhost:6379/0
    - redis://username:password@host:port/db
    - redis://host:port/db
    - redis://azure-cache.redis.cache.windows.net (Azure Redis Cache)
    """
    if not redis_url:
        # Fallback to individual environment variables
        return {
            'host': os.getenv('REDIS_HOST', 'localhost'),
            'port': int(os.getenv('REDIS_PORT', 6379)),
            'password': os.getenv('REDIS_PASSWORD'),
            'db': int(os.getenv('REDIS_DB', 0))
        }
    
    try:
        from urllib.parse import urlparse
        parsed = urlparse(redis_url)
        
        # Extract hostname
        host = parsed.hostname or 'localhost'
        
        # Determine port - Azure Redis Cache defaults to 6380 for SSL
        if parsed.port:
            port = parsed.port
        elif 'redis.cache.windows.net' in host:
            # Azure Redis Cache - use SSL port 6380
            port = 6380
        else:
            # Default Redis port
            port = 6379
        
        # Extract password
        password = parsed.password
        
        # Extract database number
        if parsed.path and parsed.path.strip('/'):
            db = int(parsed.path.lstrip('/'))
        else:
            db = 0
        
        print(f"🔍 Parsed Redis URL: host={host}, port={port}, db={db}, has_password={bool(password)}")
        
        return {
            'host': host,
            'port': port,
            'password': password,
            'db': db
        }
    except Exception as e:
        print(f"Failed to parse REDIS_URL '{redis_url}': {e}. Using defaults.")
        return {
            'host': 'localhost',
            'port': 6379,
            'password': None,
            'db': 0
        }

async def test_redis_connection():
    """Test Redis connection with current configuration"""
    try:
        import redis.asyncio as redis
        
        # Load environment variables
        load_dotenv()
        
        # Get Redis configuration
        REDIS_URL = os.getenv('REDIS_URL')
        redis_config = parse_redis_url(REDIS_URL)
        
        print("🔍 Redis Configuration:")
        print(f"   REDIS_URL: {REDIS_URL or 'Not set'}")
        print(f"   Host: {redis_config['host']}")
        print(f"   Port: {redis_config['port']}")
        print(f"   Password: {'***' if redis_config['password'] else 'None'}")
        print(f"   Database: {redis_config['db']}")
        print()
        
        # Create Redis client
        redis_client = redis.Redis(
            host=redis_config['host'],
            port=redis_config['port'],
            password=redis_config['password'],
            db=redis_config['db'],
            decode_responses=True,
            ssl=True if 'redis.cache.windows.net' in redis_config['host'] else False  # Enable SSL for Azure Redis Cache
        )
        
        # Test connection
        print("🔄 Testing Redis connection...")
        result = await redis_client.ping()
        
        if result:
            print("✅ Redis connection successful!")
            
            # Test basic operations
            print("🔄 Testing basic operations...")
            
            # Set a test key
            await redis_client.setex("test:connection", 60, "Hello Redis!")
            
            # Get the test key
            value = await redis_client.get("test:connection")
            print(f"✅ Set/Get test successful: {value}")
            
            # Test hash operations (used by traces table)
            await redis_client.hset("test:hash", mapping={
                "field1": "value1",
                "field2": "value2"
            })
            hash_data = await redis_client.hgetall("test:hash")
            print(f"✅ Hash operations test successful: {hash_data}")
            
            # Clean up test data
            await redis_client.delete("test:connection", "test:hash")
            print("✅ Test data cleaned up")
            
            return True
        else:
            print("❌ Redis ping failed")
            return False
            
    except Exception as e:
        print(f"❌ Redis connection failed: {str(e)}")
        print(f"   Error type: {type(e).__name__}")
        return False
    finally:
        try:
            await redis_client.close()
        except:
            pass

def main():
    """Main test function"""
    print("🧪 Redis Connection Test")
    print("=" * 50)
    
    # Check if redis is installed
    try:
        import redis
        print(f"✅ Redis library version: {redis.__version__}")
    except ImportError:
        print("❌ Redis library not installed. Run: pip install redis")
        return False
    
    # Run async test
    success = asyncio.run(test_redis_connection())
    
    print("=" * 50)
    if success:
        print("🎉 All tests passed! Redis is ready for deployment.")
        return True
    else:
        print("💥 Tests failed! Check your Redis configuration.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
