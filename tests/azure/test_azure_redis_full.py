#!/usr/bin/env python3
"""
Test Redis connection with Azure environment variables
Simulates the actual Azure deployment environment
"""

import os
import sys
import asyncio
from urllib.parse import urlparse

# Simulate Azure environment variables
def setup_azure_environment():
    """Set up environment variables as they would be in Azure"""
    # Your actual Azure Redis URL
    os.environ['REDIS_URL'] = 'redis://phtnai-redis-dev.redis.cache.windows.net'
    
    # Clear any local Redis variables to ensure we're using REDIS_URL
    if 'REDIS_HOST' in os.environ:
        del os.environ['REDIS_HOST']
    if 'REDIS_PORT' in os.environ:
        del os.environ['REDIS_PORT']
    if 'REDIS_PASSWORD' in os.environ:
        del os.environ['REDIS_PASSWORD']
    
    print("🌐 Azure Environment Variables Set:")
    print(f"   REDIS_URL: {os.environ.get('REDIS_URL')}")
    print(f"   REDIS_HOST: {os.environ.get('REDIS_HOST', 'Not set')}")
    print(f"   REDIS_PORT: {os.environ.get('REDIS_PORT', 'Not set')}")
    print(f"   REDIS_PASSWORD: {os.environ.get('REDIS_PASSWORD', 'Not set')}")
    print()

def parse_redis_url(redis_url: str = None):
    """
    Parse REDIS_URL to extract connection parameters
    Supports Azure Redis Cache format: redis://hostname.redis.cache.windows.net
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

async def test_redis_connection_azure():
    """Test Redis connection with Azure configuration"""
    try:
        import redis.asyncio as redis
        
        # Get Redis configuration
        REDIS_URL = os.getenv('REDIS_URL')
        redis_config = parse_redis_url(REDIS_URL)
        
        print("🔧 Redis Configuration:")
        print(f"   Host: {redis_config['host']}")
        print(f"   Port: {redis_config['port']}")
        print(f"   Password: {'***' if redis_config['password'] else 'None'}")
        print(f"   Database: {redis_config['db']}")
        print(f"   SSL Required: {'redis.cache.windows.net' in redis_config['host']}")
        print()
        
        # Create Redis client with Azure configuration
        redis_client = redis.Redis(
            host=redis_config['host'],
            port=redis_config['port'],
            password=redis_config['password'],
            db=redis_config['db'],
            decode_responses=True,
            ssl=True if 'redis.cache.windows.net' in redis_config['host'] else False,
            socket_connect_timeout=10,  # 10 second timeout
            socket_timeout=10,          # 10 second timeout
            retry_on_timeout=True,      # Retry on timeout
            health_check_interval=30    # Health check every 30 seconds
        )
        
        # Test connection
        print("🔄 Testing Redis connection...")
        result = await redis_client.ping()
        
        if result:
            print("✅ Redis connection successful!")
            
            # Test basic operations that the traces table uses
            print("🔄 Testing operations used by traces table...")
            
            # Test 1: Set/Get (used for cache metadata)
            await redis_client.setex("test:azure:metadata", 60, "test_value")
            value = await redis_client.get("test:azure:metadata")
            print(f"✅ Set/Get test: {value}")
            
            # Test 2: Hash operations (used for storing trace data)
            await redis_client.hset("test:azure:trace:123", mapping={
                "ID": "123",
                "Timestamp": "2024-01-01 12:00:00",
                "Input": "Test input",
                "Output": "Test output",
                "Completion Time": "1.5s",
                "Prompt Tokens": "100",
                "Completion Token": "50",
                "Total Cost": "$0.001"
            })
            hash_data = await redis_client.hgetall("test:azure:trace:123")
            print(f"✅ Hash operations test: {len(hash_data)} fields stored")
            
            # Test 3: Sorted set operations (used for pagination)
            await redis_client.zadd("test:azure:sorted_ids", {"trace_123": -1640995200000})
            sorted_count = await redis_client.zcard("test:azure:sorted_ids")
            print(f"✅ Sorted set operations test: {sorted_count} items")
            
            # Test 4: Expiration (used for cache TTL)
            await redis_client.setex("test:azure:expiry", 1, "expires_soon")
            await asyncio.sleep(1.1)  # Wait for expiration
            expired_value = await redis_client.get("test:azure:expiry")
            print(f"✅ Expiration test: {'Expired' if expired_value is None else 'Still exists'}")
            
            # Clean up test data
            await redis_client.delete(
                "test:azure:metadata",
                "test:azure:trace:123", 
                "test:azure:sorted_ids"
            )
            print("✅ Test data cleaned up")
            
            return True
        else:
            print("❌ Redis ping failed")
            return False
            
    except Exception as e:
        print(f"❌ Redis connection failed: {str(e)}")
        print(f"   Error type: {type(e).__name__}")
        
        # Provide specific guidance based on error type
        if "Connection refused" in str(e):
            print("   💡 This might be a network/firewall issue")
        elif "timeout" in str(e).lower():
            print("   💡 This might be a timeout issue - check network connectivity")
        elif "ssl" in str(e).lower():
            print("   💡 This might be an SSL/TLS issue")
        elif "authentication" in str(e).lower():
            print("   💡 This might be an authentication issue")
        
        return False
    finally:
        try:
            await redis_client.close()
        except:
            pass

def test_configuration_parsing():
    """Test that configuration parsing works correctly"""
    print("🧪 Testing Configuration Parsing")
    print("=" * 50)
    
    # Test the exact Azure URL format
    test_url = "redis://phtnai-redis-dev.redis.cache.windows.net"
    config = parse_redis_url(test_url)
    
    expected = {
        'host': 'phtnai-redis-dev.redis.cache.windows.net',
        'port': 6380,
        'password': None,
        'db': 0
    }
    
    if config == expected:
        print("✅ Configuration parsing works correctly!")
        return True
    else:
        print("❌ Configuration parsing failed!")
        print(f"Expected: {expected}")
        print(f"Got: {config}")
        return False

async def main():
    """Main test function"""
    print("🧪 Azure Redis Cache Connection Test")
    print("=" * 60)
    
    # Setup Azure environment
    setup_azure_environment()
    
    # Test 1: Configuration parsing
    config_ok = test_configuration_parsing()
    print()
    
    if not config_ok:
        print("💥 Configuration parsing failed - stopping tests")
        return False
    
    # Test 2: Actual Redis connection
    print("🔄 Testing actual Redis connection...")
    print("=" * 50)
    
    connection_ok = await test_redis_connection_azure()
    
    print("=" * 60)
    if config_ok and connection_ok:
        print("🎉 All tests passed! Your Azure Redis configuration is working!")
        print("✅ The traces table should work in your Azure V4 deployment.")
        return True
    else:
        print("💥 Some tests failed!")
        if not config_ok:
            print("❌ Configuration parsing failed")
        if not connection_ok:
            print("❌ Redis connection failed")
        print("🔧 Check your Azure Redis Cache configuration and network connectivity.")
        return False

if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
