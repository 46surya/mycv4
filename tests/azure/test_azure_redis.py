#!/usr/bin/env python3
"""
Test script specifically for Azure Redis Cache URL format
REDIS_URL: redis://phtnai-redis-dev.redis.cache.windows.net
"""

import os
import sys
import asyncio
from urllib.parse import urlparse

def parse_redis_url(redis_url: str = None):
    """
    Parse REDIS_URL to extract connection parameters
    Supports Azure Redis Cache format: redis://hostname.redis.cache.windows.net
    """
    if not redis_url:
        return {
            'host': 'localhost',
            'port': 6379,
            'password': None,
            'db': 0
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

def test_azure_redis_url():
    """Test the specific Azure Redis URL format"""
    print("🧪 Testing Azure Redis Cache URL Format")
    print("=" * 50)
    
    # Test your specific URL
    test_url = "redis://phtnai-redis-dev.redis.cache.windows.net"
    print(f"Testing URL: {test_url}")
    
    config = parse_redis_url(test_url)
    
    print(f"✅ Parsed configuration:")
    print(f"   Host: {config['host']}")
    print(f"   Port: {config['port']}")
    print(f"   Password: {'***' if config['password'] else 'None'}")
    print(f"   Database: {config['db']}")
    print(f"   SSL Required: {'redis.cache.windows.net' in config['host']}")
    
    # Expected results
    expected = {
        'host': 'phtnai-redis-dev.redis.cache.windows.net',
        'port': 6380,
        'password': None,
        'db': 0
    }
    
    if config == expected:
        print("✅ Configuration matches expected Azure Redis Cache format!")
        return True
    else:
        print("❌ Configuration doesn't match expected format!")
        print(f"Expected: {expected}")
        print(f"Got: {config}")
        return False

if __name__ == "__main__":
    success = test_azure_redis_url()
    print("=" * 50)
    if success:
        print("🎉 Azure Redis URL format is correctly parsed!")
        print("Your traces table should now work with this configuration.")
    else:
        print("💥 Azure Redis URL format parsing failed!")
    
    sys.exit(0 if success else 1)
