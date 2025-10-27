"""
OpenAI API Tracing Middleware
Automatically captures OpenAI API calls for observability and logging
"""

import json
import time
import uuid
from typing import Dict, Any, Optional
from datetime import datetime, timezone
import httpx
from utils.telemetry import get_logger

logger = get_logger(__name__)

class OpenAITracer:
    """Middleware to trace OpenAI API calls automatically."""
    
    def __init__(self, api_key: str, base_url: str = "https://api.openai.com/v1"):
        self.api_key = api_key
        self.base_url = base_url
        self.conversation_logs = []
    
    async def traced_chat_completion(
        self,
        model: str,
        messages: list,
        user_id: str = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Make a traced OpenAI chat completion call.
        Automatically logs the complete conversation.
        """
        conversation_id = f"trace_{int(time.time())}_{str(uuid.uuid4())[:8]}"
        start_time = time.time()
        
        # Prepare the request
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": model,
            "messages": messages,
            **kwargs
        }
        
        # Extract input message for logging
        input_message = self._extract_input_message(messages)
        
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(url, headers=headers, json=payload)
                response.raise_for_status()
                
                completion_data = response.json()
                end_time = time.time()
                
                # Extract response data
                output_message = completion_data["choices"][0]["message"]["content"]
                usage = completion_data.get("usage", {})
                input_tokens = usage.get("prompt_tokens", 0)
                output_tokens = usage.get("completion_tokens", 0)
                total_tokens = usage.get("total_tokens", input_tokens + output_tokens)
                completion_time_ms = (end_time - start_time) * 1000
                
                # Log the conversation
                await self._log_conversation_trace(
                    conversation_id=conversation_id,
                    user_id=user_id or "system",
                    model=model,
                    input_message=input_message,
                    output_message=output_message,
                    input_tokens=input_tokens,
                    output_tokens=output_tokens,
                    completion_time_ms=completion_time_ms,
                    finish_reason=completion_data["choices"][0].get("finish_reason", "stop"),
                    temperature=kwargs.get("temperature"),
                    max_tokens=kwargs.get("max_tokens")
                )
                
                logger.info(
                    "OpenAI completion traced",
                    conversation_id=conversation_id,
                    model=model,
                    total_tokens=total_tokens,
                    completion_time_ms=completion_time_ms,
                    user_id=user_id
                )
                
                return completion_data
                
        except httpx.HTTPStatusError as e:
            error_msg = f"OpenAI API error: {e.response.status_code}"
            logger.error(
                "OpenAI API call failed",
                conversation_id=conversation_id,
                status_code=e.response.status_code,
                error=error_msg
            )
            
            # Log the failed conversation
            await self._log_conversation_trace(
                conversation_id=conversation_id,
                user_id=user_id or "system",
                model=model,
                input_message=input_message,
                output_message=f"ERROR: {error_msg}",
                input_tokens=0,
                output_tokens=0,
                completion_time_ms=(time.time() - start_time) * 1000,
                finish_reason="error"
            )
            
            raise Exception(error_msg)
        
        except Exception as e:
            logger.error(
                "OpenAI tracer error",
                conversation_id=conversation_id,
                error=str(e)
            )
            raise
    
    def _extract_input_message(self, messages: list) -> str:
        """Extract the input message from OpenAI messages format."""
        if not messages:
            return ""
        
        # Get the last user message
        user_messages = [msg for msg in messages if msg.get("role") == "user"]
        if user_messages:
            return user_messages[-1].get("content", "")
        
        # Fallback to last message
        return messages[-1].get("content", "")
    
    async def _log_conversation_trace(
        self,
        conversation_id: str,
        user_id: str,
        model: str,
        input_message: str,
        output_message: str,
        input_tokens: int,
        output_tokens: int,
        completion_time_ms: float,
        finish_reason: str = "stop",
        temperature: float = None,
        max_tokens: int = None
    ):
        """Log conversation to our TechOps tracing system."""
        try:
            # In production, this would call our TechOps API
            # For now, store in memory
            trace_data = {
                "conversation_id": conversation_id,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "user_id": user_id,
                "model": model,
                "input_message": input_message,
                "output_message": output_message,
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "total_tokens": input_tokens + output_tokens,
                "completion_time_ms": completion_time_ms,
                "finish_reason": finish_reason,
                "temperature": temperature,
                "max_tokens": max_tokens
            }
            
            self.conversation_logs.append(trace_data)
            
            # Keep only last 1000 traces
            if len(self.conversation_logs) > 1000:
                self.conversation_logs.pop(0)
                
        except Exception as e:
            logger.error("Failed to log conversation trace", error=str(e))

# Global tracer instance
_openai_tracer = None

def get_openai_tracer(api_key: str = None) -> OpenAITracer:
    """Get or create the global OpenAI tracer instance."""
    global _openai_tracer
    
    if _openai_tracer is None:
        import os
        api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OpenAI API key not configured")
        _openai_tracer = OpenAITracer(api_key)
    
    return _openai_tracer

# Convenience function for agents
async def traced_openai_call(
    model: str,
    messages: list,
    user_id: str = None,
    **kwargs
) -> Dict[str, Any]:
    """
    Make a traced OpenAI API call.
    Use this instead of direct OpenAI client calls for automatic tracing.
    
    Example:
        response = await traced_openai_call(
            model="gpt-4",
            messages=[{"role": "user", "content": "Hello, world!"}],
            user_id="user_123",
            temperature=0.7
        )
    """
    tracer = get_openai_tracer()
    return await tracer.traced_chat_completion(
        model=model,
        messages=messages,
        user_id=user_id,
        **kwargs
    )
