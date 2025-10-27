#!/usr/bin/env python3
"""
Test the fixed AI conversation endpoint
"""

import asyncio
import httpx
import json

async def test_conversation_endpoint():
    """Test the /api/v1/ai/conversation endpoint after OpenAI fix"""
    
    print("🔧 Testing Fixed AI Conversation Endpoint")
    print("=" * 60)
    
    base_url = "http://127.0.0.1:3000"
    conversation_url = f"{base_url}/api/v1/ai/conversation"
    
    # Test payload
    test_payload = {
        "messages": [
            {"role": "user", "content": "Hi, I need help creating a QE automation agent"}
        ],
        "context": "agent_creation",
        "user_id": "test_user_123"
    }
    
    print(f"🎯 Testing endpoint: {conversation_url}")
    print(f"📝 Payload: {json.dumps(test_payload, indent=2)}")
    print("=" * 60)
    
    async with httpx.AsyncClient() as client:
        try:
            # Make the request
            response = await client.post(
                conversation_url,
                json=test_payload,
                headers={"Content-Type": "application/json"},
                timeout=30.0
            )
            
            print(f"\n📊 Response Status: {response.status_code}")
            
            if response.status_code == 200:
                response_data = response.json()
                print("✅ SUCCESS! AI Conversation endpoint is working!")
                print("=" * 60)
                print(f"🤖 Message: {response_data.get('message', 'No message')}")
                print(f"🎯 Complete: {response_data.get('conversation_complete', False)}")
                print(f"📊 Confidence: {response_data.get('analysis_confidence', 'N/A')}")
                print(f"🆔 Conversation ID: {response_data.get('conversation_id', 'N/A')}")
                
                if response_data.get('agent_specification'):
                    print(f"🤖 Agent Spec: {json.dumps(response_data['agent_specification'], indent=2)}")
                
                print("=" * 60)
                return True
            else:
                print(f"❌ FAILED! Status: {response.status_code}")
                print(f"📄 Response: {response.text}")
                return False
                
        except httpx.ConnectError as e:
            print(f"❌ Connection failed: {e}")
            print("💡 Make sure the server is running: python main.py")
            return False
        except Exception as e:
            print(f"❌ Request failed: {e}")
            return False

async def main():
    """Main test function"""
    print("🚀 Starting AI Conversation Endpoint Test")
    print("=" * 70)
    
    success = await test_conversation_endpoint()
    
    print("\n" + "=" * 70)
    if success:
        print("🎉 TEST PASSED - AI Conversation endpoint is working with OpenAI!")
        print("💡 The organization error has been fixed!")
    else:
        print("❌ TEST FAILED - Check server logs for details")
    print("=" * 70)

if __name__ == "__main__":
    asyncio.run(main())
