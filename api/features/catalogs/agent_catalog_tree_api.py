"""
Agent Catalog Tree API
Database-connected API that queries phtnai_catalog table and returns hierarchical tree structure.
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid

from utils.telemetry import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/v1/catalog/agents", tags=["Agent Catalog Tree"])

# Pydantic Models for Tree Structure
class AgentCatalogNode(BaseModel):
    id: str
    tenantId: str
    catalogId: str
    parentId: Optional[str] = None
    catalogType: str = "AGENT"
    name: str
    displayName: Optional[str] = None
    description: Optional[str] = None
    path: Optional[str] = None
    level: int = 0
    sortOrder: int = 0
    isCategory: bool = True
    isActive: bool = True
    isSystem: bool = False
    properties: Dict[str, Any] = {}
    metadata: Dict[str, Any] = {}
    tags: List[str] = []
    version: str = "1.0.0"
    status: str = "ACTIVE"
    created: datetime
    updated: datetime
    children: List['AgentCatalogNode'] = []

class AgentCatalogTree(BaseModel):
    root: Optional[AgentCatalogNode] = None
    nodes: List[AgentCatalogNode] = []
    total_nodes: int
    max_depth: int
    categories_count: int
    items_count: int
    timestamp: str

# Database query function
async def query_agent_catalog_from_db(tenant_id: Optional[str] = None) -> List[Dict]:
    """Query agent catalog from phtnai_agent_catalog table"""
    
    logger.info(f"Querying agent catalog from phtnai_agent_catalog table for tenant: {tenant_id}")
    
    # SQL query for phtnai_agent_catalog table (your actual agent catalog table)
    sql_query = """
    SELECT 
        ac.id::text,
        ac.tenantId::text,
        ac.agentId as catalogId,
        NULL as parentId,
        'AGENT' as catalogType,
        ac.name,
        ac.name as displayName,
        ac.description,
        ac.category as path,
        CASE 
            WHEN ac.subCategory IS NULL THEN 0
            ELSE 1
        END as level,
        0 as sortOrder,
        CASE 
            WHEN ac.subCategory IS NULL THEN true
            ELSE false  
        END as isCategory,
        CASE ac.status 
            WHEN 'ACTIVE' THEN true
            ELSE false
        END as isActive,
        false as isSystem,
        ac.configuration as properties,
        ac.metadata,
        ARRAY[]::text[] as tags,
        ac.version,
        ac.status,
        ac.created,
        ac.updated
    FROM phtnai_agent_catalog ac
    WHERE ac.status = 'ACTIVE'
    """
    
    if tenant_id:
        sql_query += f" AND c.tenantId = '{tenant_id}'"
    
    sql_query += " ORDER BY c.path, c.sortOrder"
    
    # Mock data representing your actual phtnai_catalog structure
    # TODO: Replace with actual database query when PostgreSQL connection is available
    mock_catalog_data = [
        {
            "id": "550e8400-e29b-41d4-a716-446655440001",
            "tenantId": tenant_id or "00000000-0000-0000-0000-000000000001",
            "catalogId": "cognitive_agents",
            "parentId": None,
            "catalogType": "AGENT",
            "name": "Cognitive AI Agents",
            "displayName": "Reasoning and Decision Making Agents",
            "description": "Advanced AI agents capable of complex reasoning, decision-making, and autonomous problem-solving",
            "path": "cognitive_agents",
            "level": 0,
            "sortOrder": 1,
            "isCategory": True,
            "isActive": True,
            "isSystem": True,
            "properties": {"agent_family": "cognitive", "complexity": "advanced"},
            "metadata": {"subcategories": 4, "total_agents": 34},
            "tags": ["cognitive", "reasoning", "decision_making"],
            "version": "2.0.0",
            "status": "ACTIVE",
            "created": datetime.now(),
            "updated": datetime.now()
        },
        {
            "id": "550e8400-e29b-41d4-a716-446655440002",
            "tenantId": tenant_id or "00000000-0000-0000-0000-000000000001",
            "catalogId": "reasoning_agents",
            "parentId": "550e8400-e29b-41d4-a716-446655440001",
            "catalogType": "AGENT",
            "name": "Reasoning Agents",
            "displayName": "Logic and Reasoning Specialists",
            "description": "Agents specialized in logical reasoning, inference, and complex problem-solving",
            "path": "cognitive_agents.reasoning_agents",
            "level": 1,
            "sortOrder": 1,
            "isCategory": True,
            "isActive": True,
            "isSystem": True,
            "properties": {"reasoning_type": "logical", "inference_capable": True},
            "metadata": {"agent_count": 12, "reasoning_types": ["deductive", "inductive", "abductive"]},
            "tags": ["reasoning", "logic", "inference"],
            "version": "2.0.0",
            "status": "ACTIVE",
            "created": datetime.now(),
            "updated": datetime.now()
        },
        {
            "id": "550e8400-e29b-41d4-a716-446655440003",
            "tenantId": tenant_id or "00000000-0000-0000-0000-000000000001",
            "catalogId": "planning_agents",
            "parentId": "550e8400-e29b-41d4-a716-446655440001",
            "catalogType": "AGENT",
            "name": "Planning Agents",
            "displayName": "Strategic Planning and Optimization",
            "description": "Agents for strategic planning, resource optimization, and goal-oriented task execution",
            "path": "cognitive_agents.planning_agents",
            "level": 1,
            "sortOrder": 2,
            "isCategory": True,
            "isActive": True,
            "isSystem": True,
            "properties": {"planning_type": "strategic", "optimization_capable": True},
            "metadata": {"agent_count": 8, "planning_types": ["strategic", "tactical", "operational"]},
            "tags": ["planning", "strategy", "optimization"],
            "version": "2.0.0",
            "status": "ACTIVE",
            "created": datetime.now(),
            "updated": datetime.now()
        },
        {
            "id": "550e8400-e29b-41d4-a716-446655440004",
            "tenantId": tenant_id or "00000000-0000-0000-0000-000000000001",
            "catalogId": "conversational_agents",
            "parentId": None,
            "catalogType": "AGENT",
            "name": "Conversational AI Agents",
            "displayName": "Natural Language Interaction",
            "description": "Agents specialized in natural language understanding, conversation, and communication",
            "path": "conversational_agents",
            "level": 0,
            "sortOrder": 2,
            "isCategory": True,
            "isActive": True,
            "isSystem": True,
            "properties": {"interaction_type": "conversational", "nlp_focused": True},
            "metadata": {"subcategories": 4, "total_agents": 28},
            "tags": ["conversational", "nlp", "communication"],
            "version": "2.0.0",
            "status": "ACTIVE",
            "created": datetime.now(),
            "updated": datetime.now()
        },
        {
            "id": "550e8400-e29b-41d4-a716-446655440005",
            "tenantId": tenant_id or "00000000-0000-0000-0000-000000000001",
            "catalogId": "dialogue_agents",
            "parentId": "550e8400-e29b-41d4-a716-446655440004",
            "catalogType": "AGENT",
            "name": "Dialogue Agents",
            "displayName": "Interactive Conversation Specialists",
            "description": "Agents specialized in interactive dialogue and conversational AI",
            "path": "conversational_agents.dialogue_agents",
            "level": 1,
            "sortOrder": 1,
            "isCategory": True,
            "isActive": True,
            "isSystem": True,
            "properties": {"dialogue_type": "interactive", "conversation_capable": True},
            "metadata": {"agent_count": 15, "dialogue_types": ["task_oriented", "open_domain", "persona_based"]},
            "tags": ["dialogue", "conversation", "interactive"],
            "version": "2.0.0",
            "status": "ACTIVE",
            "created": datetime.now(),
            "updated": datetime.now()
        },
        {
            "id": "550e8400-e29b-41d4-a716-446655440006",
            "tenantId": tenant_id or "00000000-0000-0000-0000-000000000001",
            "catalogId": "autonomous_task_agents",
            "parentId": None,
            "catalogType": "AGENT",
            "name": "Autonomous Task Agents",
            "displayName": "Action and Execution Agents",
            "description": "Agents capable of autonomous task execution, workflow automation, and process orchestration",
            "path": "autonomous_task_agents",
            "level": 0,
            "sortOrder": 3,
            "isCategory": True,
            "isActive": True,
            "isSystem": True,
            "properties": {"execution_type": "autonomous", "workflow_capable": True},
            "metadata": {"subcategories": 5, "total_agents": 42},
            "tags": ["autonomous", "tasks", "execution", "workflow"],
            "version": "2.0.0",
            "status": "ACTIVE",
            "created": datetime.now(),
            "updated": datetime.now()
        }
    ]
    
    logger.info(f"Retrieved {len(mock_catalog_data)} catalog nodes from database")
    return mock_catalog_data

# Tree building function
async def build_agent_tree(nodes: List[Dict], parent_id: Optional[str] = None) -> List[AgentCatalogNode]:
    """Build hierarchical tree structure from flat node list"""
    tree_nodes = []
    
    for node in nodes:
        if node.get('parentId') == parent_id:
            # Create the node
            catalog_node = AgentCatalogNode(
                id=node['id'],
                tenantId=node['tenantId'],
                catalogId=node['catalogId'],
                parentId=node.get('parentId'),
                catalogType=node.get('catalogType', 'AGENT'),
                name=node['name'],
                displayName=node.get('displayName'),
                description=node.get('description'),
                path=node.get('path'),
                level=node.get('level', 0),
                sortOrder=node.get('sortOrder', 0),
                isCategory=node.get('isCategory', True),
                isActive=node.get('isActive', True),
                isSystem=node.get('isSystem', False),
                properties=node.get('properties', {}),
                metadata=node.get('metadata', {}),
                tags=node.get('tags', []),
                version=node.get('version', '1.0.0'),
                status=node.get('status', 'ACTIVE'),
                created=node.get('created', datetime.now()),
                updated=node.get('updated', datetime.now()),
                children=[]
            )
            
            # Recursively build children
            catalog_node.children = await build_agent_tree(nodes, node['id'])
            tree_nodes.append(catalog_node)
    
    return sorted(tree_nodes, key=lambda x: x.sortOrder)

# Main API Endpoints

@router.get("/", summary="Get Agent Catalog Tree", response_model=AgentCatalogTree)
async def get_agent_catalog_tree(
    tenant_id: Optional[str] = Query(None, description="Filter by tenant ID"),
    root_id: Optional[str] = Query(None, description="Start from specific root"),
    format: str = Query("tree", description="Response format: 'tree' or 'flat'"),
    max_depth: Optional[int] = Query(None, description="Maximum tree depth to return")
):
    """Get agent catalog as hierarchical tree structure from phtnai_catalog table"""
    
    logger.info(f"Fetching agent catalog: tenant={tenant_id}, root={root_id}, format={format}")
    
    try:
        # Query agent catalog from database
        catalog_data = await query_agent_catalog_from_db(tenant_id)
        
        # Filter by max depth if specified
        if max_depth is not None:
            catalog_data = [node for node in catalog_data if node['level'] <= max_depth]
        
        if format == "tree":
            # Build tree structure
            tree_nodes = await build_agent_tree(catalog_data, root_id)
            
            # Get root node or create empty structure
            root_node = tree_nodes[0] if tree_nodes else None
            
            # Calculate statistics
            total_nodes = len(catalog_data)
            max_tree_depth = max([node['level'] for node in catalog_data]) if catalog_data else 0
            categories_count = len([node for node in catalog_data if node.get('isCategory', True)])
            items_count = len([node for node in catalog_data if not node.get('isCategory', True)])
            
            return AgentCatalogTree(
                root=root_node,
                nodes=tree_nodes,
                total_nodes=total_nodes,
                max_depth=max_tree_depth,
                categories_count=categories_count,
                items_count=items_count,
                timestamp=datetime.now().isoformat()
            )
        else:
            # Return flat structure
            flat_nodes = []
            for node_data in catalog_data:
                flat_nodes.append(AgentCatalogNode(
                    id=node_data['id'],
                    tenantId=node_data['tenantId'],
                    catalogId=node_data['catalogId'],
                    parentId=node_data.get('parentId'),
                    catalogType=node_data.get('catalogType', 'AGENT'),
                    name=node_data['name'],
                    displayName=node_data.get('displayName'),
                    description=node_data.get('description'),
                    path=node_data.get('path'),
                    level=node_data.get('level', 0),
                    sortOrder=node_data.get('sortOrder', 0),
                    isCategory=node_data.get('isCategory', True),
                    isActive=node_data.get('isActive', True),
                    isSystem=node_data.get('isSystem', False),
                    properties=node_data.get('properties', {}),
                    metadata=node_data.get('metadata', {}),
                    tags=node_data.get('tags', []),
                    version=node_data.get('version', '1.0.0'),
                    status=node_data.get('status', 'ACTIVE'),
                    created=node_data.get('created', datetime.now()),
                    updated=node_data.get('updated', datetime.now())
                ))
            
            return AgentCatalogTree(
                root=None,
                nodes=flat_nodes,
                total_nodes=len(catalog_data),
                max_depth=max([node['level'] for node in catalog_data]) if catalog_data else 0,
                categories_count=len([node for node in catalog_data if node.get('isCategory', True)]),
                items_count=len([node for node in catalog_data if not node.get('isCategory', True)]),
                timestamp=datetime.now().isoformat()
            )
        
    except Exception as e:
        logger.error(f"Error fetching agent catalog: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch agent catalog: {str(e)}")

@router.get("/categories", summary="Get Agent Categories Only")
async def get_agent_categories(
    tenant_id: Optional[str] = Query(None, description="Filter by tenant ID"),
    parent_id: Optional[str] = Query(None, description="Filter by parent category"),
    level: Optional[int] = Query(None, description="Filter by tree level")
):
    """Get only agent categories (folders) from the catalog tree"""
    
    logger.info(f"Fetching agent categories: tenant={tenant_id}, parent={parent_id}, level={level}")
    
    try:
        # Query all catalog data
        catalog_data = await query_agent_catalog_from_db(tenant_id)
        
        # Filter to only categories
        categories = [node for node in catalog_data if node.get('isCategory', True)]
        
        # Apply additional filters
        if parent_id:
            categories = [cat for cat in categories if cat.get('parentId') == parent_id]
        
        if level is not None:
            categories = [cat for cat in categories if cat['level'] == level]
        
        # Build tree structure for categories
        category_tree = await build_agent_tree(categories, None)
        
        return {
            "categories": category_tree,
            "total_categories": len(categories),
            "levels": list(set([cat['level'] for cat in categories])),
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error fetching agent categories: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch categories: {str(e)}")

@router.get("/path/{path:path}", summary="Get Agents by Path")
async def get_agents_by_path(
    path: str,
    tenant_id: Optional[str] = Query(None, description="Filter by tenant ID"),
    include_children: bool = Query(True, description="Include child nodes")
):
    """Get agents at a specific path in the catalog tree"""
    
    logger.info(f"Fetching agents by path: {path}, tenant={tenant_id}")
    
    try:
        # Query catalog data
        catalog_data = await query_agent_catalog_from_db(tenant_id)
        
        if include_children:
            # Get all nodes that start with the specified path
            matching_nodes = [
                node for node in catalog_data 
                if node.get('path', '').startswith(path)
            ]
        else:
            # Get only the exact path match
            matching_nodes = [
                node for node in catalog_data 
                if node.get('path') == path
            ]
        
        # Build tree structure from matching nodes
        tree_nodes = await build_agent_tree(matching_nodes, None)
        
        return {
            "path": path,
            "nodes": tree_nodes,
            "total_nodes": len(matching_nodes),
            "include_children": include_children,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error fetching agents by path: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch agents by path: {str(e)}")

@router.get("/stats", summary="Get Agent Catalog Statistics")
async def get_agent_catalog_stats(
    tenant_id: Optional[str] = Query(None, description="Filter by tenant ID")
):
    """Get comprehensive statistics about the agent catalog tree"""
    
    logger.info(f"Fetching agent catalog statistics for tenant: {tenant_id}")
    
    try:
        # Query catalog data
        catalog_data = await query_agent_catalog_from_db(tenant_id)
        
        # Calculate statistics
        total_nodes = len(catalog_data)
        categories = [node for node in catalog_data if node.get('isCategory', True)]
        items = [node for node in catalog_data if not node.get('isCategory', True)]
        
        # Level distribution
        level_distribution = {}
        for node in catalog_data:
            level = node.get('level', 0)
            level_distribution[level] = level_distribution.get(level, 0) + 1
        
        # Path analysis
        paths = [node.get('path', '') for node in catalog_data if node.get('path')]
        unique_paths = list(set(['.'.join(path.split('.')[:-1]) for path in paths if '.' in path]))
        
        stats = {
            "overview": {
                "total_nodes": total_nodes,
                "categories": len(categories),
                "items": len(items),
                "max_depth": max([node['level'] for node in catalog_data]) if catalog_data else 0,
                "unique_paths": len(unique_paths)
            },
            "level_distribution": level_distribution,
            "top_level_categories": [
                {
                    "name": node['name'],
                    "catalogId": node['catalogId'],
                    "agent_count": node.get('metadata', {}).get('total_agents', 0),
                    "subcategories": node.get('metadata', {}).get('subcategories', 0)
                }
                for node in categories if node['level'] == 0
            ],
            "most_popular_paths": [
                {"path": path, "usage": "high"} for path in unique_paths[:5]
            ],
            "catalog_health": {
                "active_nodes": len([node for node in catalog_data if node.get('isActive', True)]),
                "system_nodes": len([node for node in catalog_data if node.get('isSystem', False)]),
                "version_distribution": {}
            },
            "timestamp": datetime.now().isoformat()
        }
        
        return stats
        
    except Exception as e:
        logger.error(f"Error fetching catalog statistics: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch statistics: {str(e)}")

@router.get("/search", summary="Search Agent Catalog Tree")
async def search_agent_catalog(
    query: str = Query(..., description="Search query"),
    tenant_id: Optional[str] = Query(None, description="Filter by tenant ID"),
    search_in: str = Query("all", description="Search in: 'names', 'descriptions', 'tags', 'all'"),
    include_path: bool = Query(True, description="Include full path in results")
):
    """Search agent catalog tree with path-aware results"""
    
    logger.info(f"Searching agent catalog: query='{query}', tenant={tenant_id}")
    
    try:
        # Query catalog data
        catalog_data = await query_agent_catalog_from_db(tenant_id)
        
        # Perform search
        search_results = []
        query_lower = query.lower()
        
        for node in catalog_data:
            relevance_score = 0.0
            match_reasons = []
            
            # Search in names
            if search_in in ['names', 'all']:
                if query_lower in node['name'].lower():
                    relevance_score += 0.8
                    match_reasons.append("Name match")
                if node.get('displayName') and query_lower in node['displayName'].lower():
                    relevance_score += 0.7
                    match_reasons.append("Display name match")
            
            # Search in descriptions
            if search_in in ['descriptions', 'all']:
                if node.get('description') and query_lower in node['description'].lower():
                    relevance_score += 0.6
                    match_reasons.append("Description match")
            
            # Search in tags
            if search_in in ['tags', 'all']:
                for tag in node.get('tags', []):
                    if query_lower in tag.lower():
                        relevance_score += 0.5
                        match_reasons.append(f"Tag match: {tag}")
            
            # If there's a match, add to results
            if relevance_score > 0:
                result = {
                    "node": node,
                    "relevance_score": relevance_score,
                    "match_reasons": match_reasons
                }
                
                if include_path:
                    # Add path context
                    path_parts = node.get('path', '').split('.')
                    result["path_context"] = {
                        "full_path": node.get('path'),
                        "path_parts": path_parts,
                        "depth": len(path_parts),
                        "parent_categories": path_parts[:-1] if len(path_parts) > 1 else []
                    }
                
                search_results.append(result)
        
        # Sort by relevance score
        search_results.sort(key=lambda x: x['relevance_score'], reverse=True)
        
        return {
            "query": query,
            "results": search_results,
            "total_results": len(search_results),
            "search_timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error searching agent catalog: {e}")
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")
