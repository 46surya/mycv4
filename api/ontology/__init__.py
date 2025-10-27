"""
Ontological Intelligence Module
Provides semantic agent orchestration and contextual intelligence capabilities.
"""

from .ontological_orchestrator import OntologicalOrchestrator, router as ontology_router
from .semantic_agent_manager import SemanticAgentManager
from .contextual_intelligence import ContextualIntelligenceEngine

__all__ = [
    "OntologicalOrchestrator", 
    "SemanticAgentManager", 
    "ContextualIntelligenceEngine",
    "ontology_router"
]

