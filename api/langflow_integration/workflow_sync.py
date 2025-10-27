"""
Workflow Synchronization Manager
Handles synchronization between LangFlow workflows and PHTN agent specifications.
"""

import json
from typing import Dict, Any, List, Optional
from datetime import datetime
from pydantic import BaseModel

from utils.telemetry import get_logger

logger = get_logger(__name__)

class WorkflowSyncManager:
    """Manages workflow synchronization between LangFlow and PHTN"""
    
    def __init__(self):
        self.workflow_cache: Dict[str, dict] = {}
        self.sync_history: Dict[str, list] = {}
        
        logger.info("🔄 Workflow Sync Manager initialized")
    
    async def export_agent_to_workflow(self, agent_spec: dict) -> dict:
        """Convert PHTN agent specification to LangFlow workflow format"""
        
        agent_id = agent_spec.get("agent_id", f"agent_{datetime.now().timestamp()}")
        agent_type = agent_spec.get("agent_type", "general")
        
        logger.info(f"Exporting agent {agent_id} to LangFlow workflow")
        
        # Create workflow structure based on agent specification
        workflow = {
            "id": f"workflow_{agent_id}",
            "name": f"Agent {agent_spec.get('role_title', agent_type)} Workflow",
            "description": f"Auto-generated workflow for {agent_spec.get('role_title', agent_type)}",
            "version": "1.0.0",
            "created_at": datetime.now().isoformat(),
            "nodes": [],
            "edges": [],
            "metadata": {
                "source": "phtn_agent_export",
                "agent_id": agent_id,
                "agent_spec": agent_spec
            }
        }
        
        # Create nodes based on agent capabilities
        nodes = await self.create_nodes_from_agent_spec(agent_spec)
        workflow["nodes"] = nodes
        
        # Create edges to connect the nodes
        edges = await self.create_edges_from_nodes(nodes)
        workflow["edges"] = edges
        
        # Cache the workflow
        self.workflow_cache[workflow["id"]] = workflow
        
        logger.info(f"Workflow created with {len(nodes)} nodes and {len(edges)} edges")
        
        return workflow
    
    async def import_workflow_to_agent(self, workflow: dict) -> dict:
        """Convert LangFlow workflow to PHTN agent specification"""
        
        workflow_id = workflow.get("id")
        
        logger.info(f"Importing LangFlow workflow {workflow_id} to agent specification")
        
        # Extract agent specification from workflow
        agent_spec = {
            "agent_id": f"agent_from_workflow_{workflow_id}",
            "workflow_id": workflow_id,
            "agent_type": self.infer_agent_type_from_workflow(workflow),
            "role_title": workflow.get("name", "Imported Agent"),
            "description": workflow.get("description", "Agent imported from LangFlow workflow"),
            "created_from_workflow": True,
            "created_at": datetime.now().isoformat(),
            "skills": [],
            "capabilities": [],
            "workflow_nodes": workflow.get("nodes", []),
            "workflow_metadata": workflow.get("metadata", {})
        }
        
        # Analyze workflow nodes to extract capabilities
        capabilities = await self.extract_capabilities_from_nodes(workflow.get("nodes", []))
        agent_spec["capabilities"] = capabilities
        
        # Extract skills from workflow structure
        skills = await self.extract_skills_from_workflow(workflow)
        agent_spec["skills"] = skills
        
        # Determine experience level based on workflow complexity
        complexity = await self.analyze_workflow_complexity(workflow)
        agent_spec["experience_level"] = complexity["experience_level"]
        agent_spec["estimated_complexity"] = complexity["complexity_score"]
        
        logger.info(f"Agent specification created with {len(capabilities)} capabilities and {len(skills)} skills")
        
        return agent_spec
    
    async def create_nodes_from_agent_spec(self, agent_spec: dict) -> List[dict]:
        """Create LangFlow nodes from agent specification"""
        
        nodes = []
        
        # Input node
        nodes.append({
            "id": "input_node",
            "type": "InputNode",
            "position": {"x": 100, "y": 100},
            "data": {
                "label": "Input",
                "description": "Agent input processing",
                "parameters": {
                    "input_type": "text",
                    "validation": True
                }
            }
        })
        
        # Processing nodes based on agent capabilities
        capabilities = agent_spec.get("capabilities", [])
        y_position = 200
        
        for i, capability in enumerate(capabilities):
            node = {
                "id": f"capability_node_{i}",
                "type": "ProcessingNode",
                "position": {"x": 300, "y": y_position},
                "data": {
                    "label": capability.get("name", f"Capability {i}"),
                    "description": capability.get("description", ""),
                    "parameters": capability.get("parameters", {})
                }
            }
            nodes.append(node)
            y_position += 100
        
        # Decision node if agent has multiple skills
        skills = agent_spec.get("skills", [])
        if len(skills) > 1:
            nodes.append({
                "id": "decision_node",
                "type": "DecisionNode",
                "position": {"x": 500, "y": 300},
                "data": {
                    "label": "Decision Logic",
                    "description": "Route based on agent skills",
                    "parameters": {
                        "decision_criteria": skills,
                        "routing_logic": "skill_based"
                    }
                }
            })
        
        # Output node
        nodes.append({
            "id": "output_node",
            "type": "OutputNode",
            "position": {"x": 700, "y": 200},
            "data": {
                "label": "Output",
                "description": "Agent output formatting",
                "parameters": {
                    "output_format": "json",
                    "include_metadata": True
                }
            }
        })
        
        return nodes
    
    async def create_edges_from_nodes(self, nodes: List[dict]) -> List[dict]:
        """Create edges to connect workflow nodes"""
        
        edges = []
        
        if len(nodes) < 2:
            return edges
        
        # Connect input to first processing node
        edges.append({
            "id": "edge_input_to_process",
            "source": "input_node",
            "target": nodes[1]["id"],
            "type": "default"
        })
        
        # Connect processing nodes sequentially
        for i in range(1, len(nodes) - 1):
            if nodes[i]["id"] != "output_node":
                target_node = "output_node" if i == len(nodes) - 2 else nodes[i + 1]["id"]
                edges.append({
                    "id": f"edge_{i}",
                    "source": nodes[i]["id"],
                    "target": target_node,
                    "type": "default"
                })
        
        return edges
    
    def infer_agent_type_from_workflow(self, workflow: dict) -> str:
        """Infer agent type from workflow structure"""
        
        nodes = workflow.get("nodes", [])
        
        # Look for specific node types that indicate agent type
        for node in nodes:
            node_type = node.get("type", "")
            label = node.get("data", {}).get("label", "").lower()
            
            if "qa" in label or "question" in label or "test" in label:
                return "qa_agent"
            elif "code" in label or "programming" in label or "develop" in label:
                return "code_agent"
            elif "data" in label or "analysis" in label or "analytics" in label:
                return "data_agent"
            elif "customer" in label or "support" in label or "service" in label:
                return "customer_service_agent"
            elif "devops" in label or "deployment" in label or "infrastructure" in label:
                return "devops_agent"
        
        return "general_agent"
    
    async def extract_capabilities_from_nodes(self, nodes: List[dict]) -> List[dict]:
        """Extract capabilities from workflow nodes"""
        
        capabilities = []
        
        for node in nodes:
            node_data = node.get("data", {})
            node_type = node.get("type", "")
            
            if node_type in ["ProcessingNode", "DecisionNode", "CustomNode"]:
                capability = {
                    "name": node_data.get("label", f"Capability from {node_type}"),
                    "description": node_data.get("description", ""),
                    "type": node_type.lower().replace("node", ""),
                    "parameters": node_data.get("parameters", {}),
                    "source": "workflow_import"
                }
                capabilities.append(capability)
        
        return capabilities
    
    async def extract_skills_from_workflow(self, workflow: dict) -> List[str]:
        """Extract skills from workflow structure"""
        
        skills = set()
        nodes = workflow.get("nodes", [])
        
        for node in nodes:
            node_data = node.get("data", {})
            label = node_data.get("label", "").lower()
            description = node_data.get("description", "").lower()
            
            # Infer skills from node labels and descriptions
            text_to_analyze = f"{label} {description}"
            
            if any(keyword in text_to_analyze for keyword in ["python", "code", "programming", "develop"]):
                skills.add("Python Programming")
            if any(keyword in text_to_analyze for keyword in ["data", "analysis", "analytics", "statistics"]):
                skills.add("Data Analysis")
            if any(keyword in text_to_analyze for keyword in ["nlp", "text", "language", "natural"]):
                skills.add("Natural Language Processing")
            if any(keyword in text_to_analyze for keyword in ["api", "web", "http", "rest"]):
                skills.add("API Integration")
            if any(keyword in text_to_analyze for keyword in ["database", "sql", "query", "data storage"]):
                skills.add("Database Management")
            if any(keyword in text_to_analyze for keyword in ["test", "qa", "quality", "validation"]):
                skills.add("Quality Assurance")
            if any(keyword in text_to_analyze for keyword in ["devops", "deploy", "infrastructure", "cloud"]):
                skills.add("DevOps")
            if any(keyword in text_to_analyze for keyword in ["ml", "machine learning", "ai", "artificial intelligence"]):
                skills.add("Machine Learning")
        
        # Add general skills based on workflow complexity
        if len(nodes) > 5:
            skills.add("Complex Problem Solving")
        if any(node.get("type") == "DecisionNode" for node in nodes):
            skills.add("Decision Making")
        if len([n for n in nodes if n.get("type") == "ProcessingNode"]) > 3:
            skills.add("Multi-step Processing")
        
        return list(skills)
    
    async def analyze_workflow_complexity(self, workflow: dict) -> dict:
        """Analyze workflow complexity to determine experience level"""
        
        nodes = workflow.get("nodes", [])
        edges = workflow.get("edges", [])
        
        # Calculate complexity score
        complexity_score = 0
        
        # Base score from node count
        complexity_score += len(nodes) * 2
        
        # Additional score for edge complexity
        complexity_score += len(edges) * 1
        
        # Bonus for decision nodes (indicate complex logic)
        decision_nodes = [n for n in nodes if n.get("type") == "DecisionNode"]
        complexity_score += len(decision_nodes) * 5
        
        # Bonus for custom nodes
        custom_nodes = [n for n in nodes if n.get("type") == "CustomNode"]
        complexity_score += len(custom_nodes) * 3
        
        # Bonus for processing nodes (core functionality)
        processing_nodes = [n for n in nodes if n.get("type") == "ProcessingNode"]
        complexity_score += len(processing_nodes) * 2
        
        # Determine experience level
        if complexity_score < 10:
            experience_level = "Junior"
        elif complexity_score < 25:
            experience_level = "Mid"
        elif complexity_score < 40:
            experience_level = "Senior"
        else:
            experience_level = "Lead"
        
        return {
            "complexity_score": complexity_score,
            "experience_level": experience_level,
            "node_count": len(nodes),
            "edge_count": len(edges),
            "decision_nodes": len(decision_nodes),
            "custom_nodes": len(custom_nodes),
            "processing_nodes": len(processing_nodes)
        }
    
    async def sync_workflow_changes(self, workflow_id: str, changes: dict) -> dict:
        """Synchronize workflow changes back to agent"""
        
        logger.info(f"Syncing changes for workflow {workflow_id}")
        
        # Get current workflow
        workflow = self.workflow_cache.get(workflow_id)
        if not workflow:
            raise ValueError(f"Workflow {workflow_id} not found in cache")
        
        # Apply changes
        if "nodes" in changes:
            workflow["nodes"] = changes["nodes"]
        
        if "edges" in changes:
            workflow["edges"] = changes["edges"]
        
        if "metadata" in changes:
            workflow["metadata"].update(changes["metadata"])
        
        # Update timestamp
        workflow["last_modified"] = datetime.now().isoformat()
        
        # Convert back to agent specification
        updated_agent_spec = await self.import_workflow_to_agent(workflow)
        
        # Record sync history
        sync_record = {
            "timestamp": datetime.now().isoformat(),
            "workflow_id": workflow_id,
            "changes": changes,
            "updated_agent_spec": updated_agent_spec
        }
        
        if workflow_id not in self.sync_history:
            self.sync_history[workflow_id] = []
        
        self.sync_history[workflow_id].append(sync_record)
        
        # Keep only last 50 sync records per workflow
        if len(self.sync_history[workflow_id]) > 50:
            self.sync_history[workflow_id] = self.sync_history[workflow_id][-50:]
        
        logger.info(f"Workflow {workflow_id} synchronized successfully")
        
        return {
            "status": "success",
            "workflow_id": workflow_id,
            "updated_agent_spec": updated_agent_spec,
            "sync_timestamp": sync_record["timestamp"]
        }
    
    def get_cached_workflow(self, workflow_id: str) -> Optional[dict]:
        """Get cached workflow by ID"""
        return self.workflow_cache.get(workflow_id)
    
    def get_sync_history(self, workflow_id: str) -> List[dict]:
        """Get synchronization history for a workflow"""
        return self.sync_history.get(workflow_id, [])
    
    def get_all_workflows(self) -> Dict[str, dict]:
        """Get all cached workflows"""
        return self.workflow_cache.copy()
    
    def get_workflow_stats(self) -> dict:
        """Get workflow synchronization statistics"""
        total_workflows = len(self.workflow_cache)
        total_syncs = sum(len(history) for history in self.sync_history.values())
        
        return {
            "total_workflows": total_workflows,
            "total_sync_operations": total_syncs,
            "workflows_with_history": len(self.sync_history),
            "average_syncs_per_workflow": total_syncs / max(total_workflows, 1),
            "last_activity": datetime.now().isoformat()
        }

# Global workflow sync manager instance
workflow_sync_manager = WorkflowSyncManager()
