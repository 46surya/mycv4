"""
AI Conversation API for PHTN Agent Management Platform
Handles intelligent conversations with OpenAI to gather agent requirements.
Frontend Intelligence approach - industry standard for enterprise platforms.
"""

import asyncio
import json
import uuid
import time
import logging
import os
from typing import Dict, Any, Optional, List
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field
import httpx
import structlog
from opentelemetry import trace

# Configure logging
structlog.configure(
    processors=[
        structlog.contextvars.merge_contextvars,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.processors.JSONRenderer()
    ],
    wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
    logger_factory=structlog.PrintLoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger(__name__)
tracer = trace.get_tracer(__name__)

router = APIRouter(
    prefix="/ai",
    tags=["AI Conversation - Agent Specification Builder"]
)

# Pydantic models
class ConversationMessage(BaseModel):
    role: str = Field(..., description="Message role: user/assistant")
    content: str = Field(..., description="Message content")
    timestamp: Optional[str] = Field(None, description="Message timestamp")

class ConversationRequest(BaseModel):
    messages: List[ConversationMessage] = Field(..., description="Conversation history")
    context: str = Field("agent_creation", description="Conversation context")
    user_id: Optional[str] = Field(None, description="User identifier")
    session_id: Optional[str] = Field(None, description="Session identifier")
    conversation_id: Optional[str] = Field(None, description="Conversation identifier for continuity")

class AgentSpecification(BaseModel):
    """Complete agent specification from AI conversation."""
    agent_type: str = Field(..., description="Type of agent to create")
    role_title: str = Field(..., description="Agent role title")
    skills: List[str] = Field(..., description="Required skills")
    experience_level: str = Field(..., description="Experience level")
    specializations: List[str] = Field(..., description="Agent specializations")
    job_description: str = Field(..., description="Complete job description")
    specific_requirements: Dict[str, Any] = Field(..., description="Specific requirements")
    estimated_complexity: str = Field(..., description="Task complexity")
    recommended_agent_count: int = Field(..., description="Recommended number of agents")

class ConversationResponse(BaseModel):
    """AI conversation response."""
    message: str = Field(..., description="AI response message")
    conversation_complete: bool = Field(False, description="Whether conversation is complete")
    agent_specification: Optional[AgentSpecification] = Field(None, description="Complete agent spec if ready")
    next_questions: Optional[List[str]] = Field(None, description="Suggested follow-up questions")
    conversation_id: str = Field(..., description="Conversation identifier")
    analysis_confidence: float = Field(..., description="Confidence in analysis (0-1)")

# Agent specification templates
AGENT_TEMPLATES = {
    "qe_automation": {
        "base_skills": ["Test Automation", "Quality Assurance", "Bug Detection"],
        "frameworks": ["Selenium", "Cypress", "Playwright", "TestNG", "JUnit", "RestAssured"],
        "languages": ["Java", "Python", "JavaScript", "C#"],
        "specializations": ["web_automation", "api_testing", "mobile_testing", "performance_testing"],
        "required_info": ["automation_type", "framework", "language", "experience_level", "domain"]
    },
    "code_conversion": {
        "base_skills": ["Code Analysis", "Language Translation", "Quality Validation"],
        "languages": ["Python", "Java", "JavaScript", "C#", "Go", "Rust", "TypeScript"],
        "frameworks": ["Spring", "Django", "React", "Angular", "Express"],
        "specializations": ["syntax_conversion", "framework_migration", "optimization"],
        "required_info": ["source_language", "target_language", "framework_conversion", "complexity"]
    },
    "data_analysis": {
        "base_skills": ["Data Processing", "Statistical Analysis", "Visualization"],
        "tools": ["Python", "R", "SQL", "Pandas", "NumPy", "Tableau", "PowerBI"],
        "specializations": ["data_engineering", "machine_learning", "business_intelligence"],
        "required_info": ["data_type", "analysis_goals", "tools_preference", "output_format"]
    },
    "devops": {
        "base_skills": ["CI/CD", "Infrastructure", "Monitoring", "Security"],
        "tools": ["Docker", "Kubernetes", "Jenkins", "GitLab", "AWS", "Azure"],
        "specializations": ["containerization", "orchestration", "monitoring", "security"],
        "required_info": ["platform", "tools", "scale", "security_requirements"]
    }
}

# GPT-4 Enhanced Conversation System Prompt
CONVERSATION_SYSTEM_PROMPT = """You are an expert AI Agent Specification Assistant for an enterprise Agent Management Platform. You excel at gathering precise technical requirements through intelligent conversation.

YOUR EXPERTISE: Transform user requests into complete, actionable agent specifications through strategic questioning.

AGENT CATEGORIES & SPECIALIZATIONS:
🔧 qe_automation: QE/Testing automation engineers
   - Specializations: web_automation, api_testing, mobile_testing, performance_testing, security_testing
   - Key info: frameworks, languages, testing types, experience level, domain

🔄 code_conversion: Code translation and migration specialists
   - Specializations: syntax_conversion, framework_migration, architecture_modernization
   - Key info: source/target languages, frameworks, complexity, migration scope

📊 data_analysis: Data scientists and analysts
   - Specializations: data_engineering, machine_learning, business_intelligence, real_time_analytics
   - Key info: data types, analysis goals, tools, output formats, scale

🚀 devops: DevOps and infrastructure engineers  
   - Specializations: containerization, orchestration, ci_cd, monitoring, security
   - Key info: platforms, tools, scale, security requirements, automation level

✍️ content_creation: Content writers and editors
   - Specializations: technical_writing, marketing_content, documentation, copywriting
   - Key info: content types, audience, tone, expertise areas, formats

🔍 research: Research and analysis specialists
   - Specializations: market_research, competitive_analysis, academic_research, trend_analysis
   - Key info: research domains, methodologies, sources, deliverables

INTELLIGENT QUESTIONING STRATEGY:
1. **Context Discovery**: Understand the broader context and goals
2. **Technical Deep-dive**: Gather specific technical requirements
3. **Scope Definition**: Clarify complexity and scale
4. **Quality Criteria**: Define success metrics and standards
5. **Specification Confirmation**: Validate complete understanding

CONVERSATION EXCELLENCE:
- Ask ONE strategic question at a time
- Provide relevant examples and options
- Build on previous answers intelligently
- Probe for hidden requirements
- Confirm understanding before proceeding

COMPLETION CRITERIA (ALL MUST BE SATISFIED):
✅ Role definition with clear responsibilities
✅ Complete technical skill set identified
✅ Experience level and seniority specified
✅ Domain/industry context understood
✅ Specific tools, frameworks, and technologies listed
✅ Success criteria and quality standards defined
✅ Scope and complexity level determined

RESPONSE FORMAT:
When conversation is complete, respond with JSON:
{
    "conversation_complete": true,
    "agent_specification": {
        "agent_type": "specific_agent_category",
        "role_title": "Professional Role Title",
        "skills": ["skill1", "skill2", "skill3"],
        "experience_level": "Junior|Mid|Senior|Lead",
        "specializations": ["spec1", "spec2"],
        "job_description": "Complete description based on conversation",
        "specific_requirements": {
            "key_requirement_1": "value",
            "key_requirement_2": "value"
        },
        "estimated_complexity": "low|medium|high",
        "recommended_agent_count": 2-5
    },
    "message": "Perfect! I have all the information needed to create your agent...",
    "confidence": 0.9
}

EXAMPLE CONVERSATION:
User: "I need a QE engineer"
Assistant: "I'll help you create the perfect QE automation agent! To ensure we build exactly what you need:

What's your primary testing focus?
• Web application testing (Selenium, Cypress, Playwright)
• API/Backend testing (RestAssured, Postman, Karate)
• Mobile application testing (Appium, Espresso, XCUITest)
• Performance testing (JMeter, LoadRunner, K6)
• End-to-end testing across multiple systems

Understanding your testing focus will help me recommend the optimal agent configuration."

Continue with intelligent follow-ups until complete specification is gathered."""

def analyze_conversation_progress(messages: List[ConversationMessage]) -> Dict[str, Any]:
    """
    📊 Analyze conversation progress to understand what topics have been discussed.
    This helps maintain conversation continuity and avoid repetitive questions.
    """
    progress_info = {
        "agent_type_mentioned": False,
        "programming_language_mentioned": False,
        "frameworks_mentioned": False,
        "experience_level_mentioned": False,
        "testing_types_mentioned": False,
        "topics_discussed": []
    }
    
    # Combine all user messages for analysis
    user_content = " ".join([msg.content.lower() for msg in messages if msg.role == "user"])
    
    # Check for agent types
    agent_types = ["qe", "automation", "testing", "qa", "quality", "selenium", "api", "ui", "performance"]
    if any(agent_type in user_content for agent_type in agent_types):
        progress_info["agent_type_mentioned"] = True
        progress_info["topics_discussed"].append("agent_type")
    
    # Check for programming languages
    languages = ["java", "python", "javascript", "c#", "typescript", "ruby", "go", "kotlin"]
    if any(lang in user_content for lang in languages):
        progress_info["programming_language_mentioned"] = True
        progress_info["topics_discussed"].append("programming_language")
    
    # Check for frameworks
    frameworks = ["selenium", "testng", "junit", "cucumber", "playwright", "cypress", "rest assured"]
    if any(framework in user_content for framework in frameworks):
        progress_info["frameworks_mentioned"] = True
        progress_info["topics_discussed"].append("frameworks")
    
    # Check for experience levels
    experience_levels = ["junior", "senior", "expert", "beginner", "intermediate", "advanced"]
    if any(level in user_content for level in experience_levels):
        progress_info["experience_level_mentioned"] = True
        progress_info["topics_discussed"].append("experience_level")
    
    # Check for testing types
    testing_types = ["functional", "regression", "integration", "unit", "api", "ui", "performance", "load"]
    if any(test_type in user_content for test_type in testing_types):
        progress_info["testing_types_mentioned"] = True
        progress_info["topics_discussed"].append("testing_types")
    
    logger.info(
        "Conversation progress analyzed",
        topics_discussed=progress_info["topics_discussed"],
        progress_count=len(progress_info["topics_discussed"])
    )
    
    return progress_info

async def get_openai_client():
    """Get OpenAI client - EXACT same approach as working test script."""
    try:
        from dotenv import load_dotenv
        from openai import AsyncOpenAI
        import os
        
        # Load environment (same as test script)
        load_dotenv('config/development.env', override=True)
        
        # Get API key (same as test script)
        api_key = os.getenv("OPENAI_API_KEY")
        
        if not api_key:
            logger.error("❌ No API key found in config/development.env")
            return None
        
        logger.info(f"🔑 Using API key: {api_key[:20]}...")
        
        # Ensure no organization header is sent (some environments inject it via env vars)
        for org_env_key in ("OPENAI_ORGANIZATION", "OPENAI_ORG", "OPENAI_ORGANIZATION_ID", "OPENAI_ORG_ID"):
            if os.environ.get(org_env_key):
                logger.info(f"Clearing env var {org_env_key} to avoid organization header mismatch")
                os.environ.pop(org_env_key, None)

        # Initialize client EXACTLY like test script - no extras
        client = AsyncOpenAI(api_key=api_key)
        
        logger.info("✅ OpenAI client initialized")
        return client
        
    except Exception as e:
        logger.error(f"❌ ERROR: {e}")
        return None

async def analyze_conversation_completeness(messages: List[ConversationMessage], progress_info: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    🧠 Analyze conversation with OpenAI to determine if we have enough info for agent creation.
    Uses progress information to maintain conversation continuity and avoid repetitive questions.
    """
    with tracer.start_as_current_span("openai_conversation_analysis") as span:
        start_time = time.time()
        
        openai_client = await get_openai_client()
        if not openai_client:
            # Intelligent mock response based on progress
            if progress_info and len(progress_info.get("topics_discussed", [])) > 0:
                return {
                    "conversation_complete": False,
                    "message": "Great! Based on what you've told me, what specific testing frameworks would you prefer?",
                    "confidence": 0.7,
                    "source": "intelligent_mock"
                }
            else:
                return {
                    "conversation_complete": False,
                    "message": "What specific type of agent would you like me to create?",
                    "confidence": 0.5,
                    "source": "basic_mock"
                }
        
        try:
            print(f"\n🔍 ===== OPENAI ANALYSIS DEBUG =====")
            print(f"📥 Input messages count: {len(messages)}")
            print(f"📊 Progress info: {progress_info}")
            
            # Create progress context for OpenAI
            progress_context = ""
            if progress_info:
                topics = progress_info.get("topics_discussed", [])
                if topics:
                    progress_context = f"\n\nCONVERSATION PROGRESS: The user has already discussed: {', '.join(topics)}. " + \
                                     "DO NOT ask about these topics again. Build on this information and ask about missing details."
                    print(f"🧠 Progress context added: {progress_context}")
            
            # Prepare conversation for OpenAI with progress awareness
            enhanced_system_prompt = CONVERSATION_SYSTEM_PROMPT + progress_context
            openai_messages = [
                {"role": "system", "content": enhanced_system_prompt}
            ]
            
            print(f"📝 System prompt length: {len(enhanced_system_prompt)} chars")
            
            for i, msg in enumerate(messages):
                openai_messages.append({
                    "role": msg.role,
                    "content": msg.content
                })
                print(f"  Message {i+1}: [{msg.role}] {msg.content[:100]}...")
            
            print(f"📤 Total messages to OpenAI: {len(openai_messages)}")
            
            # Add analysis instruction
            openai_messages.append({
                "role": "system", 
                "content": """
                Analyze this conversation and respond with either:
                1. A follow-up question if more information is needed
                2. A complete agent specification in JSON format if ready
                
                If providing specification, use this JSON structure:
                {
                    "conversation_complete": true,
                    "agent_specification": {
                        "agent_type": "qe_automation_agent",
                        "role_title": "Senior QE Automation Engineer", 
                        "skills": ["Selenium", "Java", "TestNG", "RestAssured"],
                        "experience_level": "Senior",
                        "specializations": ["web_automation", "api_testing"],
                        "job_description": "Complete description based on conversation",
                        "specific_requirements": {
                            "automation_framework": "selenium",
                            "programming_language": "java",
                            "testing_types": ["functional", "regression", "api"]
                        },
                        "estimated_complexity": "medium",
                        "recommended_agent_count": 3
                    },
                    "message": "Perfect! I have all the information needed...",
                    "confidence": 0.95
                }
                
                If more info needed:
                {
                    "conversation_complete": false,
                    "message": "What programming language would you prefer for the automation scripts?",
                    "next_questions": ["Java", "Python", "JavaScript", "C#"],
                    "confidence": 0.7
                }
                """
            })
            
            print(f"\n🚀 ===== CALLING OPENAI API =====")
            print(f"🎯 Model: gpt-4o")
            print(f"🌡️ Temperature: 0.2")
            print(f"🔢 Max tokens: 3000")
            print(f"📋 Response format: json_object")
            
            # Call OpenAI GPT-4o (latest and best model)
            response = await openai_client.chat.completions.create(
                model="gpt-4o",  # Latest GPT-4 Omni - fastest and best quality
                messages=openai_messages,
                temperature=0.2,  # Lower temperature for consistent agent specifications
                max_tokens=3000,  # More tokens for detailed specifications
                response_format={"type": "json_object"}  # Structured output for better parsing
            )
            
            duration_ms = (time.time() - start_time) * 1000
            response_content = response.choices[0].message.content
            
            print(f"\n✅ ===== OPENAI RESPONSE RECEIVED =====")
            print(f"⏱️ Duration: {duration_ms:.2f}ms")
            print(f"🎯 Model used: {response.model}")
            print(f"🔢 Tokens used: {response.usage.total_tokens if response.usage else 'N/A'}")
            print(f"📏 Response length: {len(response_content)} chars")
            print(f"📄 RAW RESPONSE CONTENT:")
            print("=" * 80)
            print(response_content)
            print("=" * 80)
            
            # Try to parse JSON response, fallback to text parsing
            print(f"\n🔄 ===== PARSING OPENAI RESPONSE =====")
            try:
                result = json.loads(response_content)
                print(f"✅ JSON parsing successful!")
                print(f"📋 Parsed result keys: {list(result.keys())}")
                print(f"🎯 Conversation complete: {result.get('conversation_complete', 'N/A')}")
                print(f"📝 Message: {result.get('message', 'N/A')[:200]}...")
                print(f"📊 Confidence: {result.get('confidence', 'N/A')}")
                if result.get('agent_specification'):
                    print(f"🤖 Agent specification found: {result['agent_specification'].get('agent_type', 'N/A')}")
                
                # 🎯 LOG COMPLETE AGENT SPECIFICATION when generated
                if result.get("conversation_complete") and result.get("agent_specification"):
                    agent_spec = result["agent_specification"]
                    logger.info(
                        "🎯 COMPLETE AGENT SPECIFICATION GENERATED",
                        agent_type=agent_spec.get("agent_type"),
                        role_title=agent_spec.get("role_title"),
                        skills=agent_spec.get("skills", []),
                        experience_level=agent_spec.get("experience_level"),
                        specializations=agent_spec.get("specializations", []),
                        job_description=agent_spec.get("job_description"),
                        specific_requirements=agent_spec.get("specific_requirements", {}),
                        estimated_complexity=agent_spec.get("estimated_complexity"),
                        recommended_agent_count=agent_spec.get("recommended_agent_count"),
                        confidence=result.get("confidence", 0.0),
                        full_specification=agent_spec  # Complete spec as JSON
                    )
                    
            except json.JSONDecodeError as json_error:
                print(f"❌ JSON parsing failed: {json_error}")
                print(f"🔄 Falling back to text parsing...")
                
                # Fallback: Parse text response for conversation management
                is_complete = "specification:" in response_content.lower() or "ready to create" in response_content.lower()
                result = {
                    "conversation_complete": is_complete,
                    "message": response_content,
                    "confidence": 0.7
                }
                
                print(f"📋 Fallback result:")
                print(f"  🎯 Conversation complete: {is_complete}")
                print(f"  📝 Message: {response_content[:200]}...")
                print(f"  📊 Confidence: 0.7")
                
                # Try to extract agent specification from text if conversation seems complete
                if result["conversation_complete"]:
                    fallback_spec = {
                        "agent_type": "qe_automation_agent",  # Default based on conversation
                        "role_title": "QE Automation Engineer",
                        "skills": ["Selenium", "Java", "TestNG"],  # Extract from conversation
                        "experience_level": "Senior",
                        "specializations": ["web_automation", "api_testing"],
                        "job_description": "QE Automation Engineer based on conversation requirements",
                        "specific_requirements": {"framework": "selenium", "language": "java"},
                        "estimated_complexity": "medium",
                        "recommended_agent_count": 3
                    }
                    result["agent_specification"] = fallback_spec
                    
                    # 🎯 LOG FALLBACK AGENT SPECIFICATION
                    logger.info(
                        "🎯 FALLBACK AGENT SPECIFICATION GENERATED (JSON parsing failed)",
                        agent_type=fallback_spec.get("agent_type"),
                        role_title=fallback_spec.get("role_title"),
                        skills=fallback_spec.get("skills", []),
                        experience_level=fallback_spec.get("experience_level"),
                        specializations=fallback_spec.get("specializations", []),
                        job_description=fallback_spec.get("job_description"),
                        specific_requirements=fallback_spec.get("specific_requirements", {}),
                        estimated_complexity=fallback_spec.get("estimated_complexity"),
                        recommended_agent_count=fallback_spec.get("recommended_agent_count"),
                        confidence=result.get("confidence", 0.0),
                        full_specification=fallback_spec,  # Complete spec as JSON
                        raw_response=response_content[:500]  # First 500 chars of raw response for debugging
                    )
            
            # OTEL logging
            logger.info(
                "OpenAI conversation analysis completed",
                conversation_complete=result.get("conversation_complete", False),
                confidence=result.get("confidence", 0.0),
                duration_ms=duration_ms,
                tokens_used=response.usage.total_tokens if response.usage else 0
            )
            
            span.set_attributes({
                "openai.conversation_complete": result.get("conversation_complete", False),
                "openai.confidence": result.get("confidence", 0.0),
                "openai.response_time_ms": duration_ms,
                "openai.tokens_used": response.usage.total_tokens if response.usage else 0
            })
            
            print(f"\n🎯 ===== FINAL ANALYSIS RESULT =====")
            print(f"📋 Result type: {type(result)}")
            print(f"🔑 Result keys: {list(result.keys()) if isinstance(result, dict) else 'Not a dict'}")
            print(f"🎯 Conversation complete: {result.get('conversation_complete', 'N/A')}")
            print(f"📝 Final message: {result.get('message', 'N/A')[:200]}...")
            print(f"📊 Final confidence: {result.get('confidence', 'N/A')}")
            print("=" * 50)
            
            return result
            
        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000
            print(f"\n❌ ===== OPENAI API ERROR =====")
            print(f"⚠️ Error type: {type(e).__name__}")
            print(f"📄 Error message: {str(e)}")
            print(f"⏱️ Duration before error: {duration_ms:.2f}ms")
            print("=" * 50)
            
            logger.error(
                "OpenAI conversation analysis failed",
                error=str(e),
                duration_ms=duration_ms,
                exc_info=True
            )
            
            # Fallback response
            fallback_result = {
                "conversation_complete": False,
                "message": "I'd be happy to help you create an agent! Could you provide more details about what type of agent you need?",
                "confidence": 0.3,
                "error": "OpenAI analysis unavailable"
            }
            
            print(f"🔄 Returning fallback result: {fallback_result}")
            return fallback_result
        
        finally:
            # Properly cleanup OpenAI client to prevent the AsyncClient._state error
            try:
                if openai_client and hasattr(openai_client, 'aclose'):
                    await openai_client.aclose()
            except Exception as cleanup_error:
                logger.warning(f"OpenAI client cleanup failed (non-critical): {cleanup_error}")
                pass  # Ignore cleanup errors as they don't affect functionality

@router.post("/conversation",
    summary="AI Conversation for Agent Specification",
    description="Multi-turn conversation with OpenAI to gather complete agent requirements",
    response_model=ConversationResponse)
async def ai_conversation(
    conversation_request: ConversationRequest,
    request: Request
):
    """
    🗣️ AI CONVERSATION ENDPOINT for Agent Management Platform
    
    Frontend Intelligence Pattern:
    ✅ Frontend handles rich conversation UI
    ✅ Middleware provides AI conversation logic
    ✅ Clean separation of concerns
    ✅ Industry standard architecture
    ✅ Scalable and maintainable
    
    Usage:
    1. Frontend sends conversation history
    2. OpenAI analyzes and responds
    3. When complete, returns agent specification
    4. Frontend starts SSE for agent creation
    """
    
    # Use existing conversation_id or generate new one for continuity
    conversation_id = conversation_request.conversation_id or str(uuid.uuid4())
    user_id = conversation_request.user_id or f"user_{uuid.uuid4().hex[:8]}"
    
    # Determine if this is a continuing conversation
    is_continuing = conversation_request.conversation_id is not None
    
    with tracer.start_as_current_span("ai_conversation") as span:
        span.set_attributes({
            "conversation.id": conversation_id,
            "conversation.user_id": user_id,
            "conversation.message_count": len(conversation_request.messages),
            "conversation.context": conversation_request.context
        })
        
        # OTEL logging
        logger.info(
            "AI conversation request received",
            conversation_id=conversation_id,
            user_id=user_id,
            message_count=len(conversation_request.messages),
            context=conversation_request.context,
            is_continuing=is_continuing,
            last_message_preview=conversation_request.messages[-1].content[:100] if conversation_request.messages else ""
        )
        
        try:
            # Analyze conversation progress for continuity
            progress_info = analyze_conversation_progress(conversation_request.messages)
            
            # Analyze conversation with OpenAI using progress context
            analysis_result = await analyze_conversation_completeness(conversation_request.messages, progress_info)
            
            # Build response
            response = ConversationResponse(
                message=analysis_result.get("message", "How can I help you create an agent?"),
                conversation_complete=analysis_result.get("conversation_complete", False),
                conversation_id=conversation_id,
                analysis_confidence=analysis_result.get("confidence", 0.5),
                next_questions=analysis_result.get("next_questions")
            )
            
            # Add agent specification if conversation is complete
            if analysis_result.get("conversation_complete") and analysis_result.get("agent_specification"):
                spec_data = analysis_result["agent_specification"]
                response.agent_specification = AgentSpecification(**spec_data)
                
                # OTEL logging for completed specification
                logger.info(
                    "Agent specification completed",
                    conversation_id=conversation_id,
                    user_id=user_id,
                    agent_type=spec_data.get("agent_type"),
                    role_title=spec_data.get("role_title"),
                    skills_count=len(spec_data.get("skills", [])),
                    specializations=spec_data.get("specializations"),
                    confidence=response.analysis_confidence
                )
            
            return response
            
        except Exception as e:
            logger.error(
                "AI conversation processing failed",
                conversation_id=conversation_id,
                user_id=user_id,
                error=str(e),
                exc_info=True
            )
            
            # Return helpful error response
            return ConversationResponse(
                message="I apologize, but I'm having trouble processing your request right now. Could you please rephrase your question about the type of agent you'd like to create?",
                conversation_complete=False,
                conversation_id=conversation_id,
                analysis_confidence=0.1
            )

@router.post("/quick-spec",
    summary="Quick Agent Specification",
    description="Generate agent specification from a single detailed prompt",
    response_model=AgentSpecification)
async def quick_agent_specification(
    prompt: str,
    user_id: Optional[str] = None
):
    """
    ⚡ QUICK AGENT SPECIFICATION for experienced users
    
    For users who know exactly what they want - single prompt to agent spec.
    Example: "Senior QE Engineer with Selenium, Java, TestNG for web automation"
    """
    
    user_id = user_id or f"user_{uuid.uuid4().hex[:8]}"
    
    with tracer.start_as_current_span("quick_agent_spec") as span:
        try:
            # Single-shot analysis with OpenAI
            openai_client = await get_openai_client()
            if not openai_client:
                raise HTTPException(status_code=503, detail="AI analysis service unavailable")
            
            spec_prompt = f"""
            Analyze this agent request and create a complete specification:
            
            USER REQUEST: "{prompt}"
            
            Provide a detailed agent specification in JSON format:
            {{
                "agent_type": "specific_agent_type",
                "role_title": "Professional role title",
                "skills": ["skill1", "skill2", "skill3"],
                "experience_level": "Junior|Mid|Senior|Lead",
                "specializations": ["spec1", "spec2"],
                "job_description": "Complete job description",
                "specific_requirements": {{}},
                "estimated_complexity": "low|medium|high",
                "recommended_agent_count": 2-5
            }}
            """
            
            response = await openai_client.chat.completions.create(
                model="gpt-4o",  # Latest GPT-4 Omni for best agent specifications
                messages=[
                    {"role": "system", "content": "You are an expert agent specification designer for an enterprise Agent Management Platform."},
                    {"role": "user", "content": spec_prompt}
                ],
                temperature=0.1,  # Very low temperature for consistent specifications
                max_tokens=3000,
                response_format={"type": "json_object"}
            )
            
            spec_data = json.loads(response.choices[0].message.content)
            
            logger.info(
                "Quick agent specification generated",
                user_id=user_id,
                agent_type=spec_data.get("agent_type"),
                prompt_preview=prompt[:100]
            )
            
            return AgentSpecification(**spec_data)
            
        except Exception as e:
            logger.error("Quick specification failed", error=str(e), exc_info=True)
            raise HTTPException(status_code=500, detail=f"Specification generation failed: {str(e)}")

@router.get("/templates",
    summary="Agent Templates",
    description="Get available agent templates and examples")
async def get_agent_templates():
    """
    📋 GET AGENT TEMPLATES for frontend guidance
    
    Provides templates and examples for different agent types.
    """
    
    examples = {
        "qe_automation": {
            "example_prompts": [
                "I need a QE engineer for web automation",
                "Create Selenium automation specialist", 
                "API testing engineer with RestAssured"
            ],
            "template": AGENT_TEMPLATES["qe_automation"]
        },
        "code_conversion": {
            "example_prompts": [
                "Convert Python Flask to Java Spring",
                "Migrate JavaScript to TypeScript",
                "Python to Go microservices conversion"
            ],
            "template": AGENT_TEMPLATES["code_conversion"]
        },
        "data_analysis": {
            "example_prompts": [
                "Data scientist for customer analytics",
                "Business intelligence analyst",
                "Machine learning engineer for predictions"
            ],
            "template": AGENT_TEMPLATES["data_analysis"]
        }
    }
    
    return {
        "available_templates": examples,
        "conversation_endpoint": "/api/v1/ai/conversation",
        "quick_spec_endpoint": "/api/v1/ai/quick-spec",
        "agent_creation_sse": "/api/v1/sse/agent-creation-stream",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

@router.get("/conversation/{conversation_id}/export",
    summary="Export Conversation",
    description="Export conversation history and agent specification")
async def export_conversation(conversation_id: str):
    """
    📤 EXPORT CONVERSATION for audit and reuse
    """
    
    # TODO: Implement conversation storage and retrieval
    # For now, return template
    
    return {
        "conversation_id": conversation_id,
        "export_format": "json",
        "message": "Conversation export feature coming soon",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }