"""
Catalog Management Module
Provides REST API endpoints for all catalog types (tool, model, ontology).
Agent catalog is handled separately by agent_catalog_tree_api.
"""

from .tool_catalog_api import router as tool_catalog_router
from .model_catalog_api import router as model_catalog_router
from .ontology_catalog_api import router as ontology_catalog_router

__all__ = [
    "tool_catalog_router", 
    "model_catalog_router",
    "ontology_catalog_router"
]
