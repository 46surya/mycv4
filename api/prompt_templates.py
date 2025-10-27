"""
Enterprise Prompt Template Management API for PHTN Agent Management Platform
Handles dynamic prompt templates with client-specific variables and configurations.
"""

import json
import os
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
import structlog

logger = structlog.get_logger(__name__)

router = APIRouter(
    prefix="/prompts",
    tags=["Enterprise Prompt Templates"]
)

# Load client configurations
def load_client_config(client_id: str = "default_client") -> Dict[str, Any]:
    """Load client-specific configuration."""
    try:
        with open("prompts/variables/client_configs.json", "r") as f:
            configs = json.load(f)
        return configs["client_configurations"].get(client_id, configs["client_configurations"]["default_client"])
    except FileNotFoundError:
        return {
            "industry": "Technology",
            "domain": "General Enterprise", 
            "deployment": "Cloud",
            "compliance": ["GDPR"],
            "languages": ["English"]
        }

# Load conversation flows
def load_conversation_flows() -> Dict[str, Any]:
    """Load conversation flow templates."""
    try:
        with open("prompts/conversations/agent_flows.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"conversation_flows": {}}

class PromptTemplateManager:
    """Enterprise prompt template management."""
    
    def __init__(self, client_id: str = "default_client"):
        self.client_id = client_id
        self.client_config = load_client_config(client_id)
        self.conversation_flows = load_conversation_flows()
    
    def render_system_prompt(self, **context_variables) -> str:
        """Render enterprise system prompt with client context."""
        
        # Import the system prompt template
        try:
            import sys
            sys.path.append('prompts/system')
            from enterprise_conversation import EnterprisePromptManager
            
            prompt_manager = EnterprisePromptManager(self.client_config)
            return prompt_manager.get_system_prompt(**context_variables)
        except ImportError:
            # Fallback system prompt
            return f"""You are an expert AI Agent Architect for PHTN Agent Management Platform.

CLIENT CONTEXT:
🏢 Industry: {self.client_config.get('industry', 'Technology')}
🚀 Deployment: {self.client_config.get('deployment', 'Cloud')}
⚖️ Compliance: {', '.join(self.client_config.get('compliance', ['GDPR']))}

Create complete agent specifications through intelligent conversation.
Ask strategic questions to gather all requirements before providing specifications."""
    
    def get_conversation_flow(self, agent_type: str) -> Dict[str, Any]:
        """Get conversation flow for specific agent type."""
        
        flows = self.conversation_flows.get("conversation_flows", {})
        flow = flows.get(agent_type, {})
        
        if not flow:
            # Default flow
            flow = {
                "initial_questions": [
                    f"What specific {agent_type} requirements do you have?",
                    "What experience level and skills are needed?",
                    "What tools and technologies should be used?",
                    "What are the success criteria and quality standards?"
                ],
                "completion_criteria": [
                    "Role and responsibilities clearly defined",
                    "Technical requirements specified",
                    "Quality standards established"
                ]
            }
        
        return flow
    
    def render_conversation_prompt(self, agent_type: str, conversation_context: Dict[str, Any]) -> str:
        """Render conversation prompt for specific agent type."""
        
        flow = self.get_conversation_flow(agent_type)
        
        # Build dynamic prompt based on agent type and client config
        prompt = f"""You are creating {agent_type} agents for {self.client_config.get('industry', 'Technology')} industry.

CLIENT CONFIGURATION:
🏢 Industry: {self.client_config.get('industry')}
🌍 Region: {self.client_config.get('region', 'Global')}
📋 Compliance: {', '.join(self.client_config.get('compliance', []))}
🗣️ Languages: {', '.join(self.client_config.get('languages', ['English']))}

CONVERSATION FLOW FOR {agent_type.upper()}:
"""
        
        # Add initial questions
        if flow.get("initial_questions"):
            prompt += "\nINITIAL QUESTIONS:\n"
            for i, question in enumerate(flow["initial_questions"], 1):
                prompt += f"{i}. {question}\n"
        
        # Add completion criteria
        if flow.get("completion_criteria"):
            prompt += "\nCOMPLETION CRITERIA:\n"
            for criterion in flow["completion_criteria"]:
                prompt += f"✅ {criterion}\n"
        
        prompt += f"\nGather complete requirements for {self.client_config.get('industry')} {agent_type} system."
        
        return prompt

@router.get("/system/{client_id}",
    summary="Get System Prompt for Client",
    description="Get enterprise system prompt customized for specific client")
async def get_system_prompt(
    client_id: str,
    context: Optional[str] = Query(None, description="Additional context")
):
    """
    📋 GET CLIENT-SPECIFIC SYSTEM PROMPT
    
    Returns enterprise system prompt customized for client's industry,
    compliance requirements, and deployment context.
    """
    
    template_manager = PromptTemplateManager(client_id)
    
    context_variables = {}
    if context:
        context_variables["additional_context"] = context
    
    system_prompt = template_manager.render_system_prompt(**context_variables)
    
    logger.info(
        "System prompt generated",
        client_id=client_id,
        industry=template_manager.client_config.get("industry"),
        context=context
    )
    
    return {
        "client_id": client_id,
        "client_config": template_manager.client_config,
        "system_prompt": system_prompt,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

@router.get("/conversation/{agent_type}/{client_id}",
    summary="Get Conversation Flow for Agent Type",
    description="Get conversation flow template for specific agent type and client")
async def get_conversation_flow(
    agent_type: str,
    client_id: str
):
    """
    🗣️ GET CONVERSATION FLOW TEMPLATE
    
    Returns conversation flow template customized for agent type and client context.
    """
    
    template_manager = PromptTemplateManager(client_id)
    flow = template_manager.get_conversation_flow(agent_type)
    conversation_prompt = template_manager.render_conversation_prompt(agent_type, {})
    
    logger.info(
        "Conversation flow generated",
        agent_type=agent_type,
        client_id=client_id,
        industry=template_manager.client_config.get("industry")
    )
    
    return {
        "agent_type": agent_type,
        "client_id": client_id,
        "client_config": template_manager.client_config,
        "conversation_flow": flow,
        "conversation_prompt": conversation_prompt,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

@router.get("/clients",
    summary="Get Available Client Configurations",
    description="List all available client configurations and their settings")
async def get_client_configurations():
    """
    🏢 GET CLIENT CONFIGURATIONS
    
    Returns all available client configurations with their industry-specific settings.
    """
    
    try:
        with open("prompts/variables/client_configs.json", "r") as f:
            configs = json.load(f)
        
        # Return summary of client configurations
        client_summary = {}
        for client_id, config in configs["client_configurations"].items():
            client_summary[client_id] = {
                "industry": config.get("industry"),
                "domain": config.get("domain"),
                "deployment": config.get("deployment"),
                "compliance": config.get("compliance", []),
                "languages": config.get("languages", [])
            }
        
        return {
            "available_clients": client_summary,
            "total_clients": len(client_summary),
            "template_variables": configs.get("template_variables", {}),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        
    except FileNotFoundError:
        return {
            "error": "Client configurations not found",
            "available_clients": {},
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

@router.get("/flows",
    summary="Get All Conversation Flows",
    description="Get all available conversation flows for different agent types")
async def get_all_conversation_flows():
    """
    🔄 GET ALL CONVERSATION FLOWS
    
    Returns all available conversation flow templates.
    """
    
    flows = load_conversation_flows()
    
    return {
        "conversation_flows": flows.get("conversation_flows", {}),
        "available_agent_types": list(flows.get("conversation_flows", {}).keys()),
        "total_flows": len(flows.get("conversation_flows", {})),
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

@router.post("/render",
    summary="Render Template with Variables",
    description="Render a specific template with provided variables")
async def render_template(
    template_type: str,
    agent_type: str,
    client_id: str = "default_client",
    variables: Dict[str, Any] = {}
):
    """
    🎨 RENDER TEMPLATE WITH VARIABLES
    
    Renders a specific template with provided variables and client context.
    """
    
    template_manager = PromptTemplateManager(client_id)
    
    if template_type == "system":
        rendered = template_manager.render_system_prompt(**variables)
    elif template_type == "conversation":
        rendered = template_manager.render_conversation_prompt(agent_type, variables)
    else:
        raise HTTPException(status_code=400, detail=f"Unknown template type: {template_type}")
    
    logger.info(
        "Template rendered",
        template_type=template_type,
        agent_type=agent_type,
        client_id=client_id,
        variables_used=list(variables.keys())
    )
    
    return {
        "template_type": template_type,
        "agent_type": agent_type,
        "client_id": client_id,
        "variables": variables,
        "rendered_template": rendered,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
