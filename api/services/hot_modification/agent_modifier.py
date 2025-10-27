"""
Hot Agent Modification System
Enables real-time updates to running agents without stopping them.
"""

import asyncio
import json
import logging
from typing import Dict, Any, Optional
from datetime import datetime
import httpx

from utils.telemetry import get_logger
from core.config import get_settings

logger = get_logger(__name__)
settings = get_settings()

class HotAgentModifier:
    """Hot modification system for running agents"""
    
    def __init__(self):
        self.modification_history: Dict[str, list] = {}
        self.alm_orchestrator_url = getattr(settings, 'alm_orchestrator_url', 'http://127.0.0.1:8000')
        logger.info("🔥 Hot Agent Modifier initialized")
    
    async def modify_agent(self, agent_id: str, modification: dict) -> dict:
        """Apply hot modification to running agent"""
        
        mod_type = modification.get("type")
        logger.info(f"🔄 Applying {mod_type} to agent {agent_id}")
        
        try:
            if mod_type == "parameter_update":
                result = await self.update_agent_parameters(agent_id, modification)
            elif mod_type == "logic_update":
                result = await self.update_agent_logic(agent_id, modification)
            elif mod_type == "capability_add":
                result = await self.add_agent_capability(agent_id, modification)
            elif mod_type == "capability_remove":
                result = await self.remove_agent_capability(agent_id, modification)
            elif mod_type == "workflow_step_update":
                result = await self.update_workflow_step(agent_id, modification)
            elif mod_type == "prompt_update":
                result = await self.update_agent_prompt(agent_id, modification)
            elif mod_type == "model_update":
                result = await self.update_agent_model(agent_id, modification)
            else:
                raise ValueError(f"Unknown modification type: {mod_type}")
            
            # Record modification
            await self.record_modification(agent_id, modification, result)
            
            return {
                "status": "success",
                "modification_type": mod_type,
                "result": result,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"❌ Modification failed: {e}")
            return {
                "status": "error",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def update_agent_parameters(self, agent_id: str, modification: dict) -> dict:
        """Update agent parameters in real-time"""
        
        new_params = modification.get("parameters", {})
        
        # Get current agent configuration
        agent_config = await self.get_agent_config(agent_id)
        previous_params = agent_config.get("parameters", {})
        
        # Merge new parameters
        updated_params = {**previous_params, **new_params}
        agent_config["parameters"] = updated_params
        
        # Apply to running agent via ALM Orchestrator
        await self.apply_config_to_agent(agent_id, agent_config)
        
        logger.info(f"✅ Parameters updated for agent {agent_id}")
        
        return {
            "updated_parameters": new_params,
            "previous_parameters": previous_params,
            "merged_parameters": updated_params,
            "agent_status": "parameters_updated"
        }
    
    async def update_agent_logic(self, agent_id: str, modification: dict) -> dict:
        """Update agent decision logic in real-time"""
        
        new_logic = modification.get("logic", {})
        
        # Get current agent instance
        agent_config = await self.get_agent_config(agent_id)
        
        # Update decision logic
        logic_updates = {}
        if "decision_tree" in new_logic:
            logic_updates["decision_tree"] = new_logic["decision_tree"]
        
        if "rules" in new_logic:
            logic_updates["rules"] = new_logic["rules"]
        
        if "conditions" in new_logic:
            logic_updates["conditions"] = new_logic["conditions"]
        
        # Apply logic updates to agent
        await self.apply_logic_to_agent(agent_id, logic_updates)
        
        logger.info(f"✅ Logic updated for agent {agent_id}")
        
        return {
            "updated_logic": logic_updates,
            "agent_status": "logic_updated"
        }
    
    async def add_agent_capability(self, agent_id: str, modification: dict) -> dict:
        """Add new capability to running agent"""
        
        capability = modification.get("capability", {})
        capability_name = capability.get("name")
        
        if not capability_name:
            raise ValueError("Capability name is required")
        
        # Get current capabilities
        agent_config = await self.get_agent_config(agent_id)
        current_capabilities = agent_config.get("capabilities", [])
        
        # Add new capability
        if capability not in current_capabilities:
            current_capabilities.append(capability)
            agent_config["capabilities"] = current_capabilities
            
            # Apply to agent
            await self.apply_config_to_agent(agent_id, agent_config)
            
            logger.info(f"✅ Capability '{capability_name}' added to agent {agent_id}")
            
            return {
                "added_capability": capability,
                "total_capabilities": len(current_capabilities),
                "agent_status": "capability_added"
            }
        else:
            return {
                "message": f"Capability '{capability_name}' already exists",
                "agent_status": "no_change"
            }
    
    async def remove_agent_capability(self, agent_id: str, modification: dict) -> dict:
        """Remove capability from running agent"""
        
        capability_name = modification.get("capability_name")
        
        if not capability_name:
            raise ValueError("Capability name is required")
        
        # Get current capabilities
        agent_config = await self.get_agent_config(agent_id)
        current_capabilities = agent_config.get("capabilities", [])
        
        # Remove capability
        updated_capabilities = [cap for cap in current_capabilities if cap.get("name") != capability_name]
        
        if len(updated_capabilities) < len(current_capabilities):
            agent_config["capabilities"] = updated_capabilities
            
            # Apply to agent
            await self.apply_config_to_agent(agent_id, agent_config)
            
            logger.info(f"✅ Capability '{capability_name}' removed from agent {agent_id}")
            
            return {
                "removed_capability": capability_name,
                "remaining_capabilities": len(updated_capabilities),
                "agent_status": "capability_removed"
            }
        else:
            return {
                "message": f"Capability '{capability_name}' not found",
                "agent_status": "no_change"
            }
    
    async def update_workflow_step(self, agent_id: str, modification: dict) -> dict:
        """Update a specific workflow step for the agent"""
        
        step_id = modification.get("step_id")
        new_step_config = modification.get("step_config", {})
        
        if not step_id:
            raise ValueError("Step ID is required")
        
        # Get agent's current workflow
        workflow = await self.get_agent_workflow(agent_id)
        
        # Update the specific step
        if step_id in workflow.get("steps", {}):
            workflow["steps"][step_id].update(new_step_config)
            
            # Apply updated workflow
            await self.apply_workflow_to_agent(agent_id, workflow)
            
            logger.info(f"✅ Workflow step {step_id} updated for agent {agent_id}")
            
            return {
                "updated_step": step_id,
                "new_config": new_step_config,
                "workflow_status": "step_updated"
            }
        else:
            raise ValueError(f"Step {step_id} not found in agent workflow")
    
    async def update_agent_prompt(self, agent_id: str, modification: dict) -> dict:
        """Update agent's prompt template"""
        
        new_prompt = modification.get("prompt")
        prompt_type = modification.get("prompt_type", "system")
        
        if not new_prompt:
            raise ValueError("New prompt is required")
        
        # Update prompt via ALM Orchestrator
        update_payload = {
            "agent_id": agent_id,
            "update_type": "prompt_update",
            "data": {
                "prompt": new_prompt,
                "prompt_type": prompt_type
            }
        }
        
        result = await self.send_to_alm_orchestrator("/api/v1/agents/update", update_payload)
        
        logger.info(f"✅ Prompt updated for agent {agent_id}")
        
        return {
            "updated_prompt": new_prompt,
            "prompt_type": prompt_type,
            "agent_status": "prompt_updated",
            "alm_response": result
        }
    
    async def update_agent_model(self, agent_id: str, modification: dict) -> dict:
        """Update agent's AI model"""
        
        new_model = modification.get("model")
        model_params = modification.get("model_parameters", {})
        
        if not new_model:
            raise ValueError("New model is required")
        
        # Update model via ALM Orchestrator
        update_payload = {
            "agent_id": agent_id,
            "update_type": "model_update",
            "data": {
                "model": new_model,
                "parameters": model_params
            }
        }
        
        result = await self.send_to_alm_orchestrator("/api/v1/agents/update", update_payload)
        
        logger.info(f"✅ Model updated for agent {agent_id} to {new_model}")
        
        return {
            "updated_model": new_model,
            "model_parameters": model_params,
            "agent_status": "model_updated",
            "alm_response": result
        }
    
    async def get_agent_config(self, agent_id: str) -> dict:
        """Get current agent configuration from ALM Orchestrator"""
        try:
            result = await self.send_to_alm_orchestrator(f"/api/v1/agents/{agent_id}/config", method="GET")
            return result
        except Exception as e:
            logger.warning(f"Failed to get agent config from ALM, using default: {e}")
            # Return default config if ALM is unavailable
            return {
                "agent_id": agent_id,
                "status": "running",
                "parameters": {},
                "capabilities": [],
                "last_updated": datetime.now().isoformat()
            }
    
    async def get_agent_workflow(self, agent_id: str) -> dict:
        """Get agent's current workflow from ALM Orchestrator"""
        try:
            result = await self.send_to_alm_orchestrator(f"/api/v1/agents/{agent_id}/workflow", method="GET")
            return result
        except Exception as e:
            logger.warning(f"Failed to get agent workflow from ALM, using default: {e}")
            # Return default workflow if ALM is unavailable
            return {
                "workflow_id": f"workflow_{agent_id}",
                "steps": {
                    "step_1": {"type": "input", "config": {}},
                    "step_2": {"type": "process", "config": {}},
                    "step_3": {"type": "output", "config": {}}
                }
            }
    
    async def apply_config_to_agent(self, agent_id: str, config: dict):
        """Apply configuration to running agent via ALM Orchestrator"""
        update_payload = {
            "agent_id": agent_id,
            "update_type": "config_update",
            "data": config
        }
        
        try:
            result = await self.send_to_alm_orchestrator("/api/v1/agents/update", update_payload)
            logger.info(f"🔧 Config applied to agent {agent_id}")
            return result
        except Exception as e:
            logger.error(f"Failed to apply config to agent {agent_id}: {e}")
            raise
    
    async def apply_logic_to_agent(self, agent_id: str, logic: dict):
        """Apply logic updates to running agent via ALM Orchestrator"""
        update_payload = {
            "agent_id": agent_id,
            "update_type": "logic_update",
            "data": logic
        }
        
        try:
            result = await self.send_to_alm_orchestrator("/api/v1/agents/update", update_payload)
            logger.info(f"🔧 Logic applied to agent {agent_id}")
            return result
        except Exception as e:
            logger.error(f"Failed to apply logic to agent {agent_id}: {e}")
            raise
    
    async def apply_workflow_to_agent(self, agent_id: str, workflow: dict):
        """Apply workflow to running agent via ALM Orchestrator"""
        update_payload = {
            "agent_id": agent_id,
            "update_type": "workflow_update",
            "data": workflow
        }
        
        try:
            result = await self.send_to_alm_orchestrator("/api/v1/agents/update", update_payload)
            logger.info(f"🔧 Workflow applied to agent {agent_id}")
            return result
        except Exception as e:
            logger.error(f"Failed to apply workflow to agent {agent_id}: {e}")
            raise
    
    async def send_to_alm_orchestrator(self, endpoint: str, data: dict = None, method: str = "POST") -> dict:
        """Send request to ALM Orchestrator"""
        url = f"{self.alm_orchestrator_url}{endpoint}"
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                if method.upper() == "GET":
                    response = await client.get(url)
                else:
                    response = await client.request(method, url, json=data)
                
                response.raise_for_status()
                return response.json()
                
            except httpx.HTTPError as e:
                logger.error(f"HTTP error communicating with ALM Orchestrator: {e}")
                raise
            except Exception as e:
                logger.error(f"Error communicating with ALM Orchestrator: {e}")
                raise
    
    async def record_modification(self, agent_id: str, modification: dict, result: dict):
        """Record modification history"""
        if agent_id not in self.modification_history:
            self.modification_history[agent_id] = []
        
        self.modification_history[agent_id].append({
            "timestamp": datetime.now().isoformat(),
            "modification": modification,
            "result": result
        })
        
        # Keep only last 100 modifications per agent
        if len(self.modification_history[agent_id]) > 100:
            self.modification_history[agent_id] = self.modification_history[agent_id][-100:]
    
    def get_modification_history(self, agent_id: str) -> list:
        """Get modification history for an agent"""
        return self.modification_history.get(agent_id, [])
    
    def get_modification_stats(self) -> dict:
        """Get modification statistics"""
        total_agents = len(self.modification_history)
        total_modifications = sum(len(history) for history in self.modification_history.values())
        
        return {
            "total_agents_modified": total_agents,
            "total_modifications": total_modifications,
            "average_modifications_per_agent": total_modifications / max(total_agents, 1),
            "last_activity": datetime.now().isoformat()
        }

