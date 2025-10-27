#!/usr/bin/env python3
"""
🗣️ AI Conversation Sequence Test
Tests what happens when the /api/v1/ai/conversation endpoint is hit multiple times.
"""

import asyncio
import httpx
import json
from typing import List, Dict, Any

async def test_conversation_sequence():
    """Test multiple conversation requests to show the behavior."""
    
    print("🗣️ AI Conversation Sequence Test")
    print("=" * 60)
    
    base_url = "http://127.0.0.1:3000"
    conversation_url = f"{base_url}/api/v1/ai/conversation"
    
    # Test scenarios - will be updated with conversation_id from first response
    test_scenarios = [
        {
            "name": "Request 1: Initial message (NEW conversation)",
            "payload": {
                "messages": [
                    {"role": "user", "content": "Hi, I need help creating an agent"}
                ],
                "context": "agent_creation",
                "user_id": "test_user_123"
                # No conversation_id - will generate new one
            }
        },
        {
            "name": "Request 2: Follow-up (WITH conversation_id)",
            "payload": {
                "messages": [
                    {"role": "user", "content": "Hi, I need help creating an agent"},
                    {"role": "assistant", "content": "I'd be happy to help! What type of agent do you need?"},
                    {"role": "user", "content": "I need a QE automation agent"}
                ],
                "context": "agent_creation",
                "user_id": "test_user_123"
                # conversation_id will be added from first response
            }
        },
        {
            "name": "Request 3: More details (WITH conversation_id)",
            "payload": {
                "messages": [
                    {"role": "user", "content": "Hi, I need help creating an agent"},
                    {"role": "assistant", "content": "I'd be happy to help! What type of agent do you need?"},
                    {"role": "user", "content": "I need a QE automation agent"},
                    {"role": "assistant", "content": "Great! What programming language would you prefer?"},
                    {"role": "user", "content": "Java with Selenium"}
                ],
                "context": "agent_creation",
                "user_id": "test_user_123"
                # conversation_id will be added from first response
            }
        }
    ]
    
    print("🎯 Testing Conversation Endpoint Behavior")
    print("=" * 60)
    
    try:
        async with httpx.AsyncClient() as client:
            # Check if server is running
            try:
                health_response = await client.get(f"{base_url}/health", timeout=5.0)
                print(f"✅ Server is running (status: {health_response.status_code})")
            except Exception as e:
                print(f"❌ Server not accessible: {e}")
                print("💡 Start the server with: python main.py")
                return
            
            responses = []
            conversation_id = None  # Will be set from first response
            
            for i, scenario in enumerate(test_scenarios, 1):
                print(f"\n🔄 {scenario['name']}")
                print("-" * 50)
                
                # Add conversation_id to subsequent requests
                payload = scenario['payload'].copy()
                if conversation_id and i > 1:
                    payload['conversation_id'] = conversation_id
                    print(f"   🔗 Using conversation_id: {conversation_id}")
                
                try:
                    response = await client.post(
                        conversation_url,
                        json=payload,
                        headers={"Content-Type": "application/json"},
                        timeout=15.0
                    )
                    
                    if response.status_code == 200:
                        response_data = response.json()
                        responses.append(response_data)
                        
                        # Capture conversation_id from first response
                        if i == 1 and response_data.get('conversation_id'):
                            conversation_id = response_data['conversation_id']
                            print(f"   🆔 Captured conversation_id: {conversation_id}")
                        
                        print(f"✅ Status: {response.status_code}")
                        print(f"📝 Message: {response_data.get('message', 'No message')}")
                        print(f"🎯 Complete: {response_data.get('conversation_complete', False)}")
                        print(f"📊 Confidence: {response_data.get('confidence', 'N/A')}")
                        print(f"🆔 Conversation ID: {response_data.get('conversation_id', 'N/A')}")
                        
                        if response_data.get('agent_specification'):
                            print(f"🤖 Agent Spec: {json.dumps(response_data['agent_specification'], indent=2)}")
                        
                    else:
                        print(f"❌ Status: {response.status_code}")
                        print(f"📄 Error: {response.text}")
                        
                except Exception as e:
                    print(f"❌ Request failed: {e}")
            
            # Analysis
            print(f"\n" + "=" * 60)
            print("📊 BEHAVIOR ANALYSIS")
            print("=" * 60)
            
            if len(responses) >= 2:
                print("\n🔍 Key Observations:")
                
                # Check conversation IDs
                conv_ids = [r.get('conversation_id') for r in responses if r.get('conversation_id')]
                unique_ids = set(conv_ids)
                if len(unique_ids) == 1:
                    print("✅ Conversation IDs are preserved across all requests")
                    print(f"   Shared ID: {list(unique_ids)[0]}")
                else:
                    print("❌ ISSUE: Different conversation_ids used")
                    print(f"   IDs: {conv_ids}")
                    print("   This means conversation history is NOT preserved!")
                
                # Check message consistency
                messages = [r.get('message') for r in responses]
                if len(set(messages)) == 1:
                    print("❌ ISSUE: Same message repeated - no conversation progress")
                else:
                    print("✅ Messages are progressing")
                
                # Check completion status
                completions = [r.get('conversation_complete', False) for r in responses]
                print(f"📈 Completion progression: {completions}")
                
            print(f"\n💡 EXPECTED BEHAVIOR:")
            print("1. First request: Generate conversation_id, ask initial question")
            print("2. Second request: Use SAME conversation_id, build on previous context")
            print("3. Third request: Continue with SAME conversation_id, progress toward completion")
            
            print(f"\n🔧 CURRENT ISSUE:")
            print("- Line 444 in ai_conversation.py: conversation_id = str(uuid.uuid4())")
            print("- This generates a NEW ID every time instead of using existing one")
            print("- Should be: conversation_id = conversation_request.conversation_id or str(uuid.uuid4())")
            
    except Exception as e:
        print(f"❌ Test failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_conversation_sequence())
