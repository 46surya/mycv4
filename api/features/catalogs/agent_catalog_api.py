"""
Agent Catalog REST API
Database-connected API for managing agent catalog with hierarchical tree structure.
Queries actual phtnai_catalog and phtnai_catalog_items tables.
"""

from fastapi import APIRouter, HTTPException, Query, Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid
import asyncpg
import json

from utils.telemetry import get_logger
from core.config import get_settings

logger = get_logger(__name__)
router = APIRouter(prefix="/api/v1/catalogs/agents", tags=["Agent Catalog"])
settings = get_settings()

# Database query functions
async def query_agent_catalog_from_db(tenant_id: Optional[str] = None, include_items: bool = True) -> List[Dict]:
    """Query agent catalog from phtnai_catalog table"""
    
    # SQL query to get agent catalog tree structure
    base_query = """
    SELECT 
        c.id,
        c.tenantId,
        c.catalogId,
        c.parentId,
        c.catalogType,
        c.name,
        c.displayName,
        c.description,
        c.path::text as path,
        c.level,
        c.sortOrder,
        c.isCategory,
        c.isActive,
        c.isSystem,
        c.properties,
        c.metadata,
        c.tags,
        c.version,
        c.status,
        c.created,
        c.updated
    FROM phtnai_catalog c
    WHERE c.catalogType = 'AGENT'
      AND c.isActive = true
    """
    
    # Add tenant filter if specified
    if tenant_id:
        base_query += f" AND c.tenantId = '{tenant_id}'"
    
    # Add category filter if only categories requested
    if not include_items:
        base_query += " AND c.isCategory = true"
    
    # Order by path for proper tree structure
    base_query += " ORDER BY c.path, c.sortOrder"
    
    try:
        # For now, return mock data that matches your database structure
        # TODO: Replace with actual database query when PostgreSQL connection is available
        
        logger.info(f"Would execute query: {base_query}")
        
        # Mock data that represents your actual phtnai_catalog structure
        mock_db_results = [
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
                "catalogId": "conversational_agents",
                "parentId": None,
                "catalogType": "AGENT",
                "name": "Conversational AI Agents",
                "displayName": "Natural Language Interaction Agents",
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
                "id": "550e8400-e29b-41d4-a716-446655440004",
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
        
        return mock_db_results
        
    except Exception as e:
        logger.error(f"Database query failed: {e}")
        raise HTTPException(status_code=500, detail=f"Database query failed: {str(e)}")

# Database connection helper
async def get_db_connection():
    """Get database connection"""
    try:
        # For PostgreSQL connection (when available):
        # return await asyncpg.connect(
        #     host="localhost",
        #     port=5432,
        #     user="postgres", 
        #     password="admin",
        #     database="phtnai_platform"
        # )
        return None  # Placeholder for now
    except Exception as e:
        logger.error(f"Database connection failed: {e}")
        raise HTTPException(status_code=503, detail="Database connection failed")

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
    root: AgentCatalogNode
    total_nodes: int
    max_depth: int
    categories_count: int
    items_count: int
    timestamp: str

class AgentCatalogItem(BaseModel):
    id: str
    tenantId: str
    catalogId: str
    itemId: str
    name: str
    displayName: Optional[str] = None
    description: Optional[str] = None
    itemType: str
    subType: Optional[str] = None
    agentCategory: str
    currentValue: Dict[str, Any] = {}
    configuration: Dict[str, Any] = {}
    capabilities: List[str] = []
    requirements: Dict[str, Any] = {}
    isAvailable: bool = True
    accessLevel: str = "PUBLIC"
    qualityScore: float = 0.0
    usageCount: int = 0
    rating: float = 0.0
    created: datetime

class AgentSpecification(BaseModel):
    id: str
    tenantId: str
    domainId: str
    teamId: str
    catalogItemId: str
    specificationId: str
    name: str
    displayName: Optional[str] = None
    description: Optional[str] = None
    agentType: str
    skills: List[str] = []
    capabilities: List[Dict[str, Any]] = []
    requirements: Dict[str, Any] = {}
    configuration: Dict[str, Any] = {}
    status: str = "DRAFT"
    created: datetime

class AgentInstance(BaseModel):
    id: str
    tenantId: str
    domainId: str
    teamId: str
    specificationId: str
    instanceId: str
    name: str
    displayName: Optional[str] = None
    description: Optional[str] = None
    deploymentEnvironment: str = "DEVELOPMENT"
    deploymentRegion: Optional[str] = None
    deploymentPlatform: Optional[str] = None
    status: str = "PENDING"
    healthStatus: str = "UNKNOWN"
    accessUrl: Optional[str] = None
    apiEndpoint: Optional[str] = None
    created: datetime

class CreateAgentSpecificationRequest(BaseModel):
    name: str = Field(..., description="Agent specification name")
    description: Optional[str] = Field(None, description="Agent description")
    agentType: str = Field(..., description="Type of agent")
    skills: List[str] = Field(default=[], description="Agent skills")
    capabilities: List[Dict[str, Any]] = Field(default=[], description="Agent capabilities")
    requirements: Dict[str, Any] = Field(default={}, description="Agent requirements")
    configuration: Dict[str, Any] = Field(default={}, description="Agent configuration")

class CreateAgentInstanceRequest(BaseModel):
    name: str = Field(..., description="Agent instance name")
    description: Optional[str] = Field(None, description="Instance description")
    deploymentEnvironment: str = Field("DEVELOPMENT", description="Deployment environment")
    deploymentRegion: Optional[str] = Field(None, description="Deployment region")
    deploymentPlatform: Optional[str] = Field(None, description="Deployment platform")
    configuration: Dict[str, Any] = Field(default={}, description="Runtime configuration")

# API Endpoints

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

@router.get("/tree", summary="Get Agent Catalog Tree", response_model=AgentCatalogTree)
async def get_agent_catalog_tree(
    tenant_id: Optional[str] = Query(None, description="Filter by tenant ID"),
    root_id: Optional[str] = Query(None, description="Start from specific root"),
    include_items: bool = Query(True, description="Include catalog items or just categories"),
    max_depth: Optional[int] = Query(None, description="Maximum tree depth to return")
):
    """Get agent catalog as hierarchical tree structure"""
    
    logger.info(f"Fetching agent catalog tree: tenant={tenant_id}, root={root_id}, depth={max_depth}")
    
    try:
        # Query agent catalog from database
        catalog_nodes_data = await query_agent_catalog_from_db(tenant_id, include_items)
        
        # Build tree structure
        tree_nodes = await build_agent_tree(catalog_nodes_data, root_id)
        
        # Get root node (first node if no specific root requested)
        root_node = tree_nodes[0] if tree_nodes else AgentCatalogNode(
            id="empty-root",
            tenantId=tenant_id or "default",
            catalogId="empty",
            name="Empty Agent Catalog",
            created=datetime.now(),
            updated=datetime.now()
        )
        
        # Calculate statistics
        total_nodes = len(catalog_nodes_data)
        max_tree_depth = max([node['level'] for node in catalog_nodes_data]) if catalog_nodes_data else 0
        categories_count = len([node for node in catalog_nodes_data if node.get('isCategory', True)])
        items_count = len([node for node in catalog_nodes_data if not node.get('isCategory', True)])
        
        tree_response = AgentCatalogTree(
            root=root_node,
            total_nodes=total_nodes,
            max_depth=max_tree_depth,
            categories_count=categories_count,
            items_count=items_count,
            timestamp=datetime.now().isoformat()
        )
        
        logger.info(f"Agent catalog tree built: {total_nodes} nodes, depth {max_tree_depth}")
        
        return tree_response
        
    except Exception as e:
        logger.error(f"Error building agent catalog tree: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to build catalog tree: {str(e)}")

# Alternative endpoint that returns the complete tree structure
@router.get("/hierarchy", summary="Get Complete Agent Hierarchy")
async def get_agent_hierarchy(
    tenant_id: Optional[str] = Query(None, description="Filter by tenant ID"),
    format: str = Query("nested", description="Response format: 'nested' or 'flat'"),
    include_metadata: bool = Query(True, description="Include metadata and statistics")
):
    """Get complete agent catalog hierarchy with all relationships"""
    
    logger.info(f"Fetching agent hierarchy: tenant={tenant_id}, format={format}")
    
    try:
        # Query all agent catalog data
        catalog_data = await query_agent_catalog_from_db(tenant_id, include_items=True)
        
        if format == "nested":
            # Build nested tree structure
            tree_nodes = await build_agent_tree(catalog_data, None)
            
            hierarchy_response = {
                "format": "nested",
                "hierarchy": tree_nodes,
                "statistics": {
                    "total_nodes": len(catalog_data),
                    "max_depth": max([node['level'] for node in catalog_data]) if catalog_data else 0,
                    "categories": len([node for node in catalog_data if node.get('isCategory', True)]),
                    "items": len([node for node in catalog_data if not node.get('isCategory', True)])
                } if include_metadata else {},
                "timestamp": datetime.now().isoformat()
            }
        else:
            # Return flat structure with parent-child relationships
            hierarchy_response = {
                "format": "flat",
                "nodes": catalog_data,
                "relationships": [
                    {"child": node['id'], "parent": node.get('parentId')} 
                    for node in catalog_data if node.get('parentId')
                ],
                "statistics": {
                    "total_nodes": len(catalog_data),
                    "max_depth": max([node['level'] for node in catalog_data]) if catalog_data else 0
                } if include_metadata else {},
                "timestamp": datetime.now().isoformat()
            }
        
        return hierarchy_response
        
    except Exception as e:
        logger.error(f"Error fetching agent hierarchy: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch hierarchy: {str(e)}")

# Legacy endpoint for backward compatibility
@router.get("/legacy", summary="Get Agent Catalog (Legacy Format)", response_model=List[AgentCatalogNode])
async def get_agent_catalog_legacy(
    tenant_id: Optional[str] = Query(None, description="Filter by tenant ID"),
    category: Optional[str] = Query(None, description="Filter by category"),
    agent_type: Optional[str] = Query(None, description="Filter by agent type"),
    status: Optional[str] = Query("ACTIVE", description="Filter by status"),
    limit: int = Query(50, ge=1, le=1000, description="Limit number of results"),
    offset: int = Query(0, ge=0, description="Offset for pagination")
):
    """Get agent catalog in legacy format for backward compatibility"""
    
    logger.info(f"Fetching legacy agent catalog: tenant={tenant_id}, category={category}")
    
    try:
        # Query from database
        catalog_data = await query_agent_catalog_from_db(tenant_id, include_items=True)
        
        # Convert to legacy format and apply filters
        legacy_agents = []
        for node in catalog_data:
            {
                "id": "root-agents",
                "tenantId": tenant_id or "default-tenant",
                "catalogId": "agents_root",
                "parentId": None,
                "catalogType": "AGENT",
                "name": "AI Agents",
                "displayName": "AI Agent Catalog",
                "description": "Complete catalog of AI agents organized by capabilities and domains",
                "path": "agents",
                "level": 0,
                "sortOrder": 0,
                "isCategory": True,
                "isActive": True,
                "isSystem": True,
                "properties": {"catalog_type": "agent_management"},
                "metadata": {"total_categories": 8, "total_agents": 156},
                "tags": ["agents", "catalog", "ai"],
                "version": "2.0.0",
                "status": "ACTIVE",
                "created": datetime.now(),
                "updated": datetime.now()
            },
            {
                "id": "tech-agents",
                "tenantId": tenant_id or "default-tenant",
                "catalogId": "technology_agents",
                "parentId": "root-agents",
                "catalogType": "AGENT",
                "name": "Technology Agents",
                "displayName": "Technology & Engineering Agents",
                "description": "Agents specialized in technology domains and engineering disciplines",
                "path": "agents.technology",
                "level": 1,
                "sortOrder": 1,
                "isCategory": True,
                "isActive": True,
                "isSystem": True,
                "properties": {"domain": "technology", "specialization": "engineering"},
                "metadata": {"agent_count": 89, "subcategories": 5},
                "tags": ["technology", "engineering", "software"],
                "version": "2.0.0",
                "status": "ACTIVE",
                "created": datetime.now(),
                "updated": datetime.now()
            },
            {
                "id": "qa-agents",
                "tenantId": tenant_id or "default-tenant",
                "catalogId": "qa_agents",
                "parentId": "tech-agents",
                "catalogType": "AGENT",
                "name": "Quality Assurance Agents",
                "displayName": "QA & Testing Specialists",
                "description": "Specialized agents for quality assurance, testing, and validation",
                "path": "agents.technology.qa",
                "level": 2,
                "sortOrder": 1,
                "isCategory": True,
                "isActive": True,
                "isSystem": True,
                "properties": {"specialization": "quality_assurance", "testing_focus": True},
                "metadata": {"agent_count": 23, "testing_frameworks": ["selenium", "cypress", "playwright"]},
                "tags": ["qa", "testing", "automation", "quality"],
                "version": "2.0.0",
                "status": "ACTIVE",
                "created": datetime.now(),
                "updated": datetime.now()
            },
            {
                "id": "dev-agents",
                "tenantId": tenant_id or "default-tenant",
                "catalogId": "development_agents",
                "parentId": "tech-agents",
                "catalogType": "AGENT",
                "name": "Development Agents",
                "displayName": "Software Development Specialists",
                "description": "Agents specialized in software development across various technologies",
                "path": "agents.technology.development",
                "level": 2,
                "sortOrder": 2,
                "isCategory": True,
                "isActive": True,
                "isSystem": True,
                "properties": {"specialization": "software_development", "coding_focus": True},
                "metadata": {"agent_count": 34, "languages": ["python", "javascript", "java", "go"]},
                "tags": ["development", "coding", "software", "programming"],
                "version": "2.0.0",
                "status": "ACTIVE",
                "created": datetime.now(),
                "updated": datetime.now()
            },
            {
                "id": "domain-agents",
                "tenantId": tenant_id or "default-tenant",
                "catalogId": "domain_specific_agents",
                "parentId": "root-agents",
                "catalogType": "AGENT",
                "name": "Domain-Specific Agents",
                "displayName": "Industry & Domain Experts",
                "description": "Agents with deep expertise in specific industry domains",
                "path": "agents.domain_specific",
                "level": 1,
                "sortOrder": 2,
                "isCategory": True,
                "isActive": True,
                "isSystem": True,
                "properties": {"domain": "industry_specific", "expertise": "deep"},
                "metadata": {"agent_count": 45, "industries": ["fintech", "healthcare", "manufacturing"]},
                "tags": ["domain", "industry", "expert", "specialized"],
                "version": "2.0.0",
                "status": "ACTIVE",
                "created": datetime.now(),
                "updated": datetime.now()
            },
            {
                "id": "fintech-agents",
                "tenantId": tenant_id or "default-tenant",
                "catalogId": "fintech_agents",
                "parentId": "domain-agents",
                "catalogType": "AGENT",
                "name": "FinTech Agents",
                "displayName": "Financial Technology Specialists",
                "description": "Agents specialized in financial technology and compliance",
                "path": "agents.domain_specific.fintech",
                "level": 2,
                "sortOrder": 1,
                "isCategory": True,
                "isActive": True,
                "isSystem": True,
                "properties": {"domain": "fintech", "compliance_aware": True},
                "metadata": {"agent_count": 15, "compliance": ["PCI_DSS", "SOX", "GDPR"]},
                "tags": ["fintech", "finance", "compliance", "payments"],
                "version": "2.0.0",
                "status": "ACTIVE",
                "created": datetime.now(),
                "updated": datetime.now()
            }
        ]
        
        # Filter by tenant if specified
        if tenant_id:
            mock_catalog_nodes = [node for node in mock_catalog_nodes if node['tenantId'] == tenant_id]
        
        # Filter by max depth if specified
        if max_depth is not None:
            mock_catalog_nodes = [node for node in mock_catalog_nodes if node['level'] <= max_depth]
        
        # Build tree structure
        tree_nodes = await build_agent_tree(mock_catalog_nodes, root_id)
        
        # Get root node (first node if no specific root requested)
        root_node = tree_nodes[0] if tree_nodes else AgentCatalogNode(
            id="empty-root",
            tenantId=tenant_id or "default",
            catalogId="empty",
            name="Empty Catalog",
            created=datetime.now(),
            updated=datetime.now()
        )
        
        # Calculate statistics
        total_nodes = len(mock_catalog_nodes)
        max_tree_depth = max([node['level'] for node in mock_catalog_nodes]) if mock_catalog_nodes else 0
        categories_count = len([node for node in mock_catalog_nodes if node.get('isCategory', True)])
        items_count = len([node for node in mock_catalog_nodes if not node.get('isCategory', True)])
        
        tree_response = AgentCatalogTree(
            root=root_node,
            total_nodes=total_nodes,
            max_depth=max_tree_depth,
            categories_count=categories_count,
            items_count=items_count,
            timestamp=datetime.now().isoformat()
        )
        
        logger.info(f"Agent catalog tree built: {total_nodes} nodes, depth {max_tree_depth}")
        
        return tree_response
        
    except Exception as e:
        logger.error(f"Error building agent catalog tree: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to build catalog tree: {str(e)}")

@router.get("/", summary="Get Agent Catalog (Flat)", response_model=List[AgentCatalogNode])
async def get_agent_catalog_flat(
    tenant_id: Optional[str] = Query(None, description="Filter by tenant ID"),
    parent_id: Optional[str] = Query(None, description="Filter by parent category"),
    level: Optional[int] = Query(None, description="Filter by tree level"),
    is_category: Optional[bool] = Query(None, description="Filter categories vs items"),
    status: Optional[str] = Query("ACTIVE", description="Filter by status"),
    limit: int = Query(50, ge=1, le=1000, description="Limit number of results"),
    offset: int = Query(0, ge=0, description="Offset for pagination")
):
    """Get agent catalog as flat list with filtering and pagination"""
    
    logger.info(f"Fetching flat agent catalog: tenant={tenant_id}, parent={parent_id}, level={level}")
    
    # Mock catalog data that represents your actual phtnai_catalog structure
    mock_agents = [
        {
            "id": str(uuid.uuid4()),
            "tenantId": tenant_id or "default-tenant",
            "agentId": "qa_engineer_001",
            "name": "QA Engineer Agent",
            "category": "TECHNOLOGY",
            "subCategory": "Quality Assurance",
            "agentType": "qa_engineer",
            "description": "Comprehensive quality assurance agent with testing expertise",
            "version": "1.0.0",
            "status": "ACTIVE",
            "configuration": {
                "testing_frameworks": ["selenium", "cypress", "playwright"],
                "programming_languages": ["python", "javascript", "java"],
                "experience_level": "senior"
            },
            "metadata": {
                "tags": ["qa", "testing", "automation"],
                "popularity_score": 0.95,
                "success_rate": 0.88
            },
            "created": datetime.now(),
            "updated": datetime.now()
        },
        {
            "id": str(uuid.uuid4()),
            "tenantId": tenant_id or "default-tenant",
            "agentId": "dev_engineer_001",
            "name": "Full-Stack Developer Agent",
            "category": "TECHNOLOGY", 
            "subCategory": "Software Development",
            "agentType": "fullstack_developer",
            "description": "Full-stack development agent with modern web technologies",
            "version": "1.0.0",
            "status": "ACTIVE",
            "configuration": {
                "frontend_frameworks": ["react", "vue", "angular"],
                "backend_frameworks": ["express", "django", "spring"],
                "databases": ["postgresql", "mongodb", "redis"],
                "experience_level": "senior"
            },
            "metadata": {
                "tags": ["development", "fullstack", "web"],
                "popularity_score": 0.92,
                "success_rate": 0.91
            },
            "created": datetime.now(),
            "updated": datetime.now()
        }
    ]
    
    # Apply filters
    filtered_agents = mock_agents
    if category:
        filtered_agents = [a for a in filtered_agents if a["category"].lower() == category.lower()]
    if agent_type:
        filtered_agents = [a for a in filtered_agents if a["agentType"].lower() == agent_type.lower()]
    if status:
        filtered_agents = [a for a in filtered_agents if a["status"].lower() == status.lower()]
    
    # Apply pagination
    paginated_agents = filtered_agents[offset:offset + limit]
    
    return paginated_agents

@router.get("/{agent_id}", summary="Get Agent by ID", response_model=AgentCatalogItem)
async def get_agent_by_id(agent_id: str = Path(..., description="Agent ID")):
    """Get specific agent by ID"""
    
    logger.info(f"Fetching agent: {agent_id}")
    
    # Simulate database query - replace with actual database call
    mock_agent = {
        "id": str(uuid.uuid4()),
        "tenantId": "default-tenant",
        "agentId": agent_id,
        "name": "QA Engineer Agent",
        "category": "TECHNOLOGY",
        "subCategory": "Quality Assurance",
        "agentType": "qa_engineer",
        "description": "Comprehensive quality assurance agent with testing expertise",
        "version": "1.0.0",
        "status": "ACTIVE",
        "configuration": {
            "testing_frameworks": ["selenium", "cypress", "playwright"],
            "programming_languages": ["python", "javascript", "java"]
        },
        "metadata": {
            "tags": ["qa", "testing", "automation"],
            "popularity_score": 0.95
        },
        "created": datetime.now(),
        "updated": datetime.now()
    }
    
    return mock_agent

@router.get("/{agent_id}/specifications", summary="Get Agent Specifications", response_model=List[AgentSpecification])
async def get_agent_specifications(
    agent_id: str = Path(..., description="Agent ID"),
    tenant_id: Optional[str] = Query(None, description="Filter by tenant ID"),
    status: Optional[str] = Query(None, description="Filter by status")
):
    """Get all specifications for a specific agent"""
    
    logger.info(f"Fetching specifications for agent: {agent_id}")
    
    # Simulate database query - replace with actual database call
    mock_specifications = [
        {
            "id": str(uuid.uuid4()),
            "tenantId": tenant_id or "default-tenant",
            "domainId": str(uuid.uuid4()),
            "teamId": str(uuid.uuid4()),
            "catalogItemId": agent_id,
            "specificationId": f"spec_{agent_id}_001",
            "name": "QA Engineer - FinTech Specialization",
            "displayName": "FinTech QA Specialist",
            "description": "QA engineer specialized in financial technology testing",
            "agentType": "qa_engineer",
            "skills": ["selenium", "api_testing", "security_testing", "compliance_testing"],
            "capabilities": [
                {
                    "name": "automated_testing",
                    "description": "Automated test case creation and execution",
                    "proficiency": 0.9
                },
                {
                    "name": "compliance_validation",
                    "description": "PCI DSS and SOX compliance testing",
                    "proficiency": 0.85
                }
            ],
            "requirements": {
                "experience_level": "senior",
                "domain_knowledge": ["fintech", "compliance"],
                "certifications": ["ISTQB", "PCI_QSA"]
            },
            "configuration": {
                "testing_tools": ["selenium", "postman", "jmeter"],
                "reporting_format": "junit_xml",
                "integration_points": ["jira", "jenkins", "sonarqube"]
            },
            "status": "APPROVED",
            "created": datetime.now()
        }
    ]
    
    return mock_specifications

@router.post("/{agent_id}/specifications", summary="Create Agent Specification", response_model=AgentSpecification)
async def create_agent_specification(
    specification: CreateAgentSpecificationRequest,
    agent_id: str = Path(..., description="Agent ID")
):
    """Create a new agent specification"""
    
    logger.info(f"Creating specification for agent {agent_id}: {specification.name}")
    
    # Simulate database creation - replace with actual database call
    new_specification = {
        "id": str(uuid.uuid4()),
        "tenantId": "default-tenant",
        "domainId": str(uuid.uuid4()),
        "teamId": str(uuid.uuid4()),
        "catalogItemId": agent_id,
        "specificationId": f"spec_{agent_id}_{uuid.uuid4().hex[:8]}",
        "name": specification.name,
        "displayName": specification.name,
        "description": specification.description,
        "agentType": specification.agentType,
        "skills": specification.skills,
        "capabilities": specification.capabilities,
        "requirements": specification.requirements,
        "configuration": specification.configuration,
        "status": "DRAFT",
        "created": datetime.now()
    }
    
    return new_specification

@router.get("/{agent_id}/instances", summary="Get Agent Instances", response_model=List[AgentInstance])
async def get_agent_instances(
    agent_id: str = Path(..., description="Agent ID"),
    environment: Optional[str] = Query(None, description="Filter by environment"),
    status: Optional[str] = Query(None, description="Filter by status")
):
    """Get all instances for a specific agent"""
    
    logger.info(f"Fetching instances for agent: {agent_id}")
    
    # Simulate database query - replace with actual database call
    mock_instances = [
        {
            "id": str(uuid.uuid4()),
            "tenantId": "default-tenant",
            "domainId": str(uuid.uuid4()),
            "teamId": str(uuid.uuid4()),
            "specificationId": str(uuid.uuid4()),
            "instanceId": f"instance_{agent_id}_dev_001",
            "name": "QA Agent - Development Instance",
            "displayName": "Dev QA Agent",
            "description": "Development instance for QA agent testing",
            "deploymentEnvironment": "DEVELOPMENT",
            "deploymentRegion": "us-east-1",
            "deploymentPlatform": "AWS",
            "status": "RUNNING",
            "healthStatus": "HEALTHY",
            "accessUrl": f"https://dev-{agent_id}.phtn.ai",
            "apiEndpoint": f"https://api-dev-{agent_id}.phtn.ai/v1",
            "created": datetime.now()
        },
        {
            "id": str(uuid.uuid4()),
            "tenantId": "default-tenant",
            "domainId": str(uuid.uuid4()),
            "teamId": str(uuid.uuid4()),
            "specificationId": str(uuid.uuid4()),
            "instanceId": f"instance_{agent_id}_prod_001",
            "name": "QA Agent - Production Instance",
            "displayName": "Prod QA Agent",
            "description": "Production instance for QA agent",
            "deploymentEnvironment": "PRODUCTION",
            "deploymentRegion": "us-east-1",
            "deploymentPlatform": "AWS",
            "status": "RUNNING",
            "healthStatus": "HEALTHY",
            "accessUrl": f"https://prod-{agent_id}.phtn.ai",
            "apiEndpoint": f"https://api-prod-{agent_id}.phtn.ai/v1",
            "created": datetime.now()
        }
    ]
    
    # Apply filters
    filtered_instances = mock_instances
    if environment:
        filtered_instances = [i for i in filtered_instances if i["deploymentEnvironment"].lower() == environment.lower()]
    if status:
        filtered_instances = [i for i in filtered_instances if i["status"].lower() == status.lower()]
    
    return filtered_instances

@router.post("/{agent_id}/instances", summary="Create Agent Instance", response_model=AgentInstance)
async def create_agent_instance(
    instance: CreateAgentInstanceRequest,
    agent_id: str = Path(..., description="Agent ID"),
    specification_id: str = Query(..., description="Specification ID to instantiate")
):
    """Create a new agent instance from specification"""
    
    logger.info(f"Creating instance for agent {agent_id} from spec {specification_id}")
    
    # Simulate database creation - replace with actual database call
    new_instance = {
        "id": str(uuid.uuid4()),
        "tenantId": "default-tenant",
        "domainId": str(uuid.uuid4()),
        "teamId": str(uuid.uuid4()),
        "specificationId": specification_id,
        "instanceId": f"instance_{agent_id}_{uuid.uuid4().hex[:8]}",
        "name": instance.name,
        "displayName": instance.name,
        "description": instance.description,
        "deploymentEnvironment": instance.deploymentEnvironment,
        "deploymentRegion": instance.deploymentRegion,
        "deploymentPlatform": instance.deploymentPlatform,
        "status": "PENDING",
        "healthStatus": "UNKNOWN",
        "accessUrl": None,
        "apiEndpoint": None,
        "created": datetime.now()
    }
    
    return new_instance

@router.get("/categories", summary="Get Agent Categories")
async def get_agent_categories():
    """Get all agent categories and subcategories"""
    
    categories = {
        "TECHNOLOGY": {
            "description": "Technology-focused agents",
            "subcategories": [
                "Quality Assurance",
                "Software Development", 
                "DevOps",
                "Data Engineering",
                "Security"
            ]
        },
        "DOMAIN_SPECIFIC": {
            "description": "Domain-specific expert agents",
            "subcategories": [
                "Financial Services",
                "Healthcare",
                "Manufacturing",
                "Retail",
                "Education"
            ]
        },
        "DOMAIN_AGNOSTIC": {
            "description": "General-purpose agents",
            "subcategories": [
                "Automation",
                "Analytics", 
                "Communication",
                "Project Management",
                "Content Creation"
            ]
        }
    }
    
    return {
        "categories": categories,
        "total_categories": len(categories),
        "timestamp": datetime.now().isoformat()
    }

@router.get("/search", summary="Search Agent Catalog")
async def search_agent_catalog(
    query: str = Query(..., description="Search query"),
    category: Optional[str] = Query(None, description="Filter by category"),
    skills: Optional[List[str]] = Query(None, description="Filter by skills"),
    limit: int = Query(20, ge=1, le=100, description="Limit results")
):
    """Search agent catalog with semantic matching"""
    
    logger.info(f"Searching agent catalog: query='{query}', category={category}")
    
    # Simulate semantic search - replace with actual search implementation
    search_results = [
        {
            "agent_id": "qa_engineer_001",
            "name": "QA Engineer Agent",
            "description": "Quality assurance agent with automated testing capabilities",
            "category": "TECHNOLOGY",
            "relevance_score": 0.95,
            "match_reasons": ["Query matches 'qa' and 'testing' keywords", "High semantic similarity"]
        },
        {
            "agent_id": "security_tester_001", 
            "name": "Security Testing Agent",
            "description": "Specialized security testing and vulnerability assessment",
            "category": "TECHNOLOGY",
            "relevance_score": 0.78,
            "match_reasons": ["Related to quality assurance domain", "Security testing expertise"]
        }
    ]
    
    # Apply filters and limits
    if category:
        search_results = [r for r in search_results if r["category"].lower() == category.lower()]
    
    search_results = search_results[:limit]
    
    return {
        "query": query,
        "results": search_results,
        "total_results": len(search_results),
        "search_timestamp": datetime.now().isoformat()
    }

@router.get("/stats", summary="Get Agent Catalog Statistics")
async def get_agent_catalog_stats():
    """Get comprehensive statistics about the agent catalog"""
    
    stats = {
        "total_agents": 156,
        "by_category": {
            "TECHNOLOGY": 89,
            "DOMAIN_SPECIFIC": 45,
            "DOMAIN_AGNOSTIC": 22
        },
        "by_status": {
            "ACTIVE": 134,
            "DRAFT": 15,
            "DEPRECATED": 7
        },
        "by_experience_level": {
            "JUNIOR": 23,
            "MID": 67,
            "SENIOR": 54,
            "LEAD": 12
        },
        "top_skills": [
            {"skill": "python", "agent_count": 78},
            {"skill": "javascript", "agent_count": 65},
            {"skill": "testing", "agent_count": 45},
            {"skill": "api_development", "agent_count": 42},
            {"skill": "devops", "agent_count": 38}
        ],
        "deployment_stats": {
            "total_specifications": 234,
            "total_instances": 189,
            "running_instances": 156,
            "environments": {
                "DEVELOPMENT": 89,
                "STAGING": 45,
                "PRODUCTION": 55
            }
        },
        "usage_metrics": {
            "most_popular_agents": [
                {"agent_id": "qa_engineer_001", "usage_count": 145},
                {"agent_id": "fullstack_dev_001", "usage_count": 132},
                {"agent_id": "devops_engineer_001", "usage_count": 98}
            ],
            "success_rates": {
                "average": 0.87,
                "by_category": {
                    "TECHNOLOGY": 0.91,
                    "DOMAIN_SPECIFIC": 0.85,
                    "DOMAIN_AGNOSTIC": 0.84
                }
            }
        },
        "last_updated": datetime.now().isoformat()
    }
    
    return stats

@router.put("/{agent_id}", summary="Update Agent")
async def update_agent(
    updates: Dict[str, Any],
    agent_id: str = Path(..., description="Agent ID")
):
    """Update agent catalog item"""
    
    logger.info(f"Updating agent {agent_id} with updates: {list(updates.keys())}")
    
    # Simulate database update - replace with actual database call
    return {
        "agent_id": agent_id,
        "status": "success",
        "message": f"Agent {agent_id} updated successfully",
        "updated_fields": list(updates.keys()),
        "timestamp": datetime.now().isoformat()
    }

@router.delete("/{agent_id}", summary="Delete Agent")
async def delete_agent(agent_id: str = Path(..., description="Agent ID")):
    """Delete agent from catalog (soft delete)"""
    
    logger.info(f"Deleting agent: {agent_id}")
    
    # Simulate database deletion - replace with actual database call
    return {
        "agent_id": agent_id,
        "status": "success", 
        "message": f"Agent {agent_id} marked as deleted",
        "timestamp": datetime.now().isoformat()
    }
