#!/usr/bin/env python3
"""
Simple OpenAI API Test - Ask about Python language
"""

import asyncio
import os
from dotenv import load_dotenv

async def test_openai_simple_question():
    """Test OpenAI API with a simple question about Python"""
    
    print("🐍 OpenAI Simple Question Test")
    print("=" * 50)
    
    # Load environment
    load_dotenv('config/development.env', override=True)
    
    # Get API key
    api_key = os.getenv("OPENAI_API_KEY")
    
    if not api_key:
        print("❌ No API key found in config/development.env")
        return
    
    print(f"🔑 Using API key: {api_key[:20]}...")
    print(f"🔑 Key length: {len(api_key)}")
    
    try:
        # Import OpenAI
        from openai import AsyncOpenAI
        
        # Initialize client
        client = AsyncOpenAI(api_key=api_key)
        
        print("✅ OpenAI client initialized")
        
        # Test question
        question = "Tell me about Python programming language in 2-3 sentences."
        
        print(f"\n🤔 Question: {question}")
        print("🔄 Sending to OpenAI...")
        
        # Make API call
        response = await client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "user", "content": question}
            ],
            max_tokens=150,
            temperature=0.7
        )
        
        # Get response
        answer = response.choices[0].message.content
        
        print("\n✅ SUCCESS! OpenAI responded:")
        print("=" * 50)
        print(f"🤖 Answer: {answer}")
        print("=" * 50)
        
        # Additional info
        print(f"\n📊 Usage:")
        print(f"   Prompt tokens: {response.usage.prompt_tokens}")
        print(f"   Completion tokens: {response.usage.completion_tokens}")
        print(f"   Total tokens: {response.usage.total_tokens}")
        
        return True
        
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        print(f"   Error type: {type(e).__name__}")
        
        # Check specific error types
        if "401" in str(e):
            print("   💡 This is an authentication error - check your API key")
        elif "organization" in str(e).lower():
            print("   💡 This is an organization error - check your OpenAI org settings")
        elif "insufficient" in str(e).lower():
            print("   💡 This is a permissions error - check your API key scopes")
        
        return False

async def main():
    """Main test function"""
    print("🚀 Starting OpenAI Simple Question Test")
    print("=" * 60)
    
    success = await test_openai_simple_question()
    
    print("\n" + "=" * 60)
    if success:
        print("🎉 TEST PASSED - OpenAI API is working!")
    else:
        print("❌ TEST FAILED - OpenAI API is not working")
    print("=" * 60)

if __name__ == "__main__":
    asyncio.run(main())
