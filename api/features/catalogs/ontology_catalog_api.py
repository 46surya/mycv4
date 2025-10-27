"""
Ontology Catalog REST API
Comprehensive API for managing ontology catalog, templates, specifications, and instances.
"""

from fastapi import APIRouter, HTTPException, Query, Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid

from utils.telemetry import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/v1/catalogs/ontologies", tags=["Ontology Catalog"])

# Pydantic Models
class OntologyCatalogItem(BaseModel):
    id: str
    tenantId: str
    ontologyId: str
    parentId: Optional[str] = None
    name: str
    displayName: Optional[str] = None
    description: Optional[str] = None
    path: Optional[str] = None
    level: int = 0
    isCategory: bool = True
    isActive: bool = True
    properties: Dict[str, Any] = {}
    metadata: Dict[str, Any] = {}
    tags: List[str] = []
    version: str = "1.0.0"
    status: str = "ACTIVE"
    created: datetime

class OntologyTemplate(BaseModel):
    id: str
    tenantId: str
    catalogId: str
    itemId: str
    name: str
    displayName: Optional[str] = None
    description: Optional[str] = None
    itemType: str
    subType: Optional[str] = None
    ontologyCategory: str
    ontologyFormat: str
    namespace: Optional[str] = None
    language: Optional[str] = None
    conceptCount: int = 0
    relationshipCount: int = 0
    axiomCount: int = 0
    qualityScore: float = 0.0
    isAvailable: bool = True
    accessLevel: str = "PUBLIC"
    created: datetime

class OntologySpecification(BaseModel):
    id: str
    tenantId: str
    domainId: str
    teamId: str
    templateId: str
    specificationId: str
    name: str
    displayName: Optional[str] = None
    description: Optional[str] = None
    purpose: Optional[str] = None
    ontologyStructure: Dict[str, Any] = {}
    customConcepts: List[Dict[str, Any]] = []
    customRelationships: List[Dict[str, Any]] = []
    customRules: List[Dict[str, Any]] = []
    status: str = "DRAFT"
    created: datetime

class OntologyInstance(BaseModel):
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
    conceptCount: int = 0
    relationshipCount: int = 0
    axiomCount: int = 0
    accessUrl: Optional[str] = None
    sparqlEndpoint: Optional[str] = None
    apiEndpoint: Optional[str] = None
    created: datetime

class CreateOntologySpecificationRequest(BaseModel):
    name: str = Field(..., description="Ontology specification name")
    description: Optional[str] = Field(None, description="Ontology description")
    purpose: Optional[str] = Field(None, description="Purpose of this ontology")
    ontologyStructure: Dict[str, Any] = Field(default={}, description="Ontology structure")
    customConcepts: List[Dict[str, Any]] = Field(default=[], description="Custom concepts")
    customRelationships: List[Dict[str, Any]] = Field(default=[], description="Custom relationships")
    customRules: List[Dict[str, Any]] = Field(default=[], description="Custom rules/axioms")

# API Endpoints

@router.get("/", summary="Get Ontology Catalog", response_model=List[OntologyCatalogItem])
async def get_ontology_catalog(
    tenant_id: Optional[str] = Query(None, description="Filter by tenant ID"),
    parent_id: Optional[str] = Query(None, description="Filter by parent category"),
    level: Optional[int] = Query(None, description="Filter by hierarchy level"),
    is_category: Optional[bool] = Query(None, description="Filter categories vs items"),
    status: Optional[str] = Query("ACTIVE", description="Filter by status"),
    limit: int = Query(50, ge=1, le=1000, description="Limit number of results"),
    offset: int = Query(0, ge=0, description="Offset for pagination")
):
    """Get ontology catalog with hierarchical filtering and pagination"""
    
    logger.info(f"Fetching ontology catalog: tenant={tenant_id}, parent={parent_id}, level={level}")
    
    # Mock ontology catalog data
    mock_ontologies = [
        {
            "id": str(uuid.uuid4()),
            "tenantId": tenant_id or "default-tenant",
            "ontologyId": "agent_management_ontology",
            "parentId": None,
            "name": "Agent Management Ontology",
            "displayName": "AI Agent Management Domain",
            "description": "Comprehensive ontology for AI agent management and orchestration",
            "path": "agent_management",
            "level": 0,
            "isCategory": True,
            "isActive": True,
            "properties": {
                "domain_focus": "agent_management",
                "complexity_level": "advanced",
                "maturity": "production_ready"
            },
            "metadata": {
                "conceptual_coverage": ["agents", "skills", "teams", "projects", "orchestration"],
                "use_cases": ["agent_discovery", "intelligent_onboarding", "contextual_coordination"],
                "industry_applications": ["technology", "finance", "healthcare"]
            },
            "tags": ["agent_management", "ontology", "ai", "orchestration"],
            "version": "2.0.0",
            "status": "ACTIVE",
            "created": datetime.now()
        },
        {
            "id": str(uuid.uuid4()),
            "tenantId": tenant_id or "default-tenant",
            "ontologyId": "skill_taxonomy_ontology",
            "parentId": str(uuid.uuid4()),
            "name": "Skill Taxonomy Ontology",
            "displayName": "Professional Skills Classification",
            "description": "Hierarchical classification of professional skills and competencies",
            "path": "agent_management.skills",
            "level": 1,
            "isCategory": True,
            "isActive": True,
            "properties": {
                "taxonomy_type": "hierarchical",
                "skill_categories": ["technical", "soft", "domain", "tool", "methodology"],
                "classification_depth": 4
            },
            "metadata": {
                "skill_count": 1247,
                "category_count": 45,
                "relationship_count": 2890
            },
            "tags": ["skills", "taxonomy", "classification", "competency"],
            "version": "1.5.0",
            "status": "ACTIVE",
            "created": datetime.now()
        },
        {
            "id": str(uuid.uuid4()),
            "tenantId": tenant_id or "default-tenant",
            "ontologyId": "organizational_context_ontology",
            "parentId": str(uuid.uuid4()),
            "name": "Organizational Context Ontology",
            "displayName": "Enterprise Organizational Structure",
            "description": "Ontology modeling organizational structures, roles, and relationships",
            "path": "agent_management.organization",
            "level": 1,
            "isCategory": False,
            "isActive": True,
            "properties": {
                "scope": "enterprise_wide",
                "entities": ["teams", "domains", "roles", "projects", "processes"],
                "relationship_types": ["reports_to", "collaborates_with", "manages", "supports"]
            },
            "metadata": {
                "entity_count": 567,
                "relationship_count": 1234,
                "rule_count": 89
            },
            "tags": ["organization", "structure", "roles", "enterprise"],
            "version": "1.2.0", 
            "status": "ACTIVE",
            "created": datetime.now()
        }
    ]
    
    # Apply filters
    filtered_ontologies = mock_ontologies
    if parent_id:
        filtered_ontologies = [o for o in filtered_ontologies if o.get("parentId") == parent_id]
    if level is not None:
        filtered_ontologies = [o for o in filtered_ontologies if o["level"] == level]
    if is_category is not None:
        filtered_ontologies = [o for o in filtered_ontologies if o["isCategory"] == is_category]
    if status:
        filtered_ontologies = [o for o in filtered_ontologies if o["status"].lower() == status.lower()]
    
    # Apply pagination
    paginated_ontologies = filtered_ontologies[offset:offset + limit]
    
    return paginated_ontologies

@router.get("/templates", summary="Get Ontology Templates", response_model=List[OntologyTemplate])
async def get_ontology_templates(
    tenant_id: Optional[str] = Query(None, description="Filter by tenant ID"),
    catalog_id: Optional[str] = Query(None, description="Filter by catalog ID"),
    item_type: Optional[str] = Query(None, description="Filter by item type"),
    ontology_category: Optional[str] = Query(None, description="Filter by ontology category"),
    limit: int = Query(50, ge=1, le=1000, description="Limit number of results")
):
    """Get ontology templates with filtering"""
    
    logger.info(f"Fetching ontology templates: catalog={catalog_id}, type={item_type}")
    
    # Mock template data
    mock_templates = [
        {
            "id": str(uuid.uuid4()),
            "tenantId": tenant_id or "default-tenant",
            "catalogId": catalog_id or str(uuid.uuid4()),
            "itemId": "fintech_domain_ontology",
            "name": "FinTech Domain Ontology",
            "displayName": "Financial Technology Domain Knowledge",
            "description": "Comprehensive ontology for financial technology domain",
            "itemType": "DOMAIN_ONTOLOGY",
            "subType": "INDUSTRY_SPECIFIC",
            "ontologyCategory": "BUSINESS",
            "ontologyFormat": "OWL-DL",
            "namespace": "http://phtn.ai/ontologies/fintech/",
            "language": "OWL-DL",
            "conceptCount": 456,
            "relationshipCount": 789,
            "axiomCount": 234,
            "qualityScore": 4.2,
            "isAvailable": True,
            "accessLevel": "PUBLIC",
            "created": datetime.now()
        },
        {
            "id": str(uuid.uuid4()),
            "tenantId": tenant_id or "default-tenant",
            "catalogId": catalog_id or str(uuid.uuid4()),
            "itemId": "qa_methodology_ontology",
            "name": "QA Methodology Ontology",
            "displayName": "Quality Assurance Best Practices",
            "description": "Ontology capturing QA methodologies, processes, and best practices",
            "itemType": "METHODOLOGY_ONTOLOGY",
            "subType": "PROCESS_FOCUSED",
            "ontologyCategory": "TECHNICAL",
            "ontologyFormat": "RDF-S",
            "namespace": "http://phtn.ai/ontologies/qa_methodology/",
            "language": "RDFS",
            "conceptCount": 234,
            "relationshipCount": 456,
            "axiomCount": 123,
            "qualityScore": 4.0,
            "isAvailable": True,
            "accessLevel": "PUBLIC",
            "created": datetime.now()
        }
    ]
    
    return mock_templates[:limit]

@router.get("/specifications", summary="Get Ontology Specifications", response_model=List[OntologySpecification])
async def get_ontology_specifications(
    tenant_id: Optional[str] = Query(None, description="Filter by tenant ID"),
    domain_id: Optional[str] = Query(None, description="Filter by domain ID"),
    team_id: Optional[str] = Query(None, description="Filter by team ID"),
    status: Optional[str] = Query(None, description="Filter by status"),
    limit: int = Query(50, ge=1, le=1000, description="Limit number of results")
):
    """Get ontology specifications with filtering"""
    
    logger.info(f"Fetching ontology specifications: domain={domain_id}, team={team_id}")
    
    # Mock specification data
    mock_specifications = [
        {
            "id": str(uuid.uuid4()),
            "tenantId": tenant_id or "default-tenant",
            "domainId": domain_id or str(uuid.uuid4()),
            "teamId": team_id or str(uuid.uuid4()),
            "templateId": str(uuid.uuid4()),
            "specificationId": "qa_fintech_ontology_spec_001",
            "name": "QA FinTech Ontology Specification",
            "displayName": "FinTech QA Domain Ontology",
            "description": "Customized ontology for QA processes in financial technology",
            "purpose": "Enable semantic understanding of QA processes in FinTech context",
            "ontologyStructure": {
                "core_concepts": ["QAProcess", "TestCase", "Compliance", "Risk", "Validation"],
                "relationships": ["validates", "compliesWith", "mitigates", "requires"],
                "hierarchies": ["TestType", "ComplianceLevel", "RiskCategory"]
            },
            "customConcepts": [
                {
                    "name": "PCI_DSS_Test",
                    "description": "Test cases specific to PCI DSS compliance",
                    "properties": ["compliance_level", "test_scope", "validation_criteria"]
                },
                {
                    "name": "FinancialTransaction",
                    "description": "Financial transaction processing concept",
                    "properties": ["amount", "currency", "timestamp", "validation_status"]
                }
            ],
            "customRelationships": [
                {
                    "name": "validates_compliance",
                    "description": "Relationship between test and compliance requirement",
                    "domain": "QAProcess",
                    "range": "ComplianceRequirement"
                }
            ],
            "customRules": [
                {
                    "name": "compliance_validation_rule",
                    "description": "All financial transactions must pass PCI DSS validation",
                    "logic": "FinancialTransaction → ∃validates_compliance.PCI_DSS_Test"
                }
            ],
            "status": "APPROVED",
            "created": datetime.now()
        }
    ]
    
    return mock_specifications[:limit]

@router.get("/instances", summary="Get Ontology Instances", response_model=List[OntologyInstance])
async def get_ontology_instances(
    tenant_id: Optional[str] = Query(None, description="Filter by tenant ID"),
    environment: Optional[str] = Query(None, description="Filter by environment"),
    status: Optional[str] = Query(None, description="Filter by status"),
    health_status: Optional[str] = Query(None, description="Filter by health status"),
    limit: int = Query(50, ge=1, le=1000, description="Limit number of results")
):
    """Get ontology instances with filtering"""
    
    logger.info(f"Fetching ontology instances: tenant={tenant_id}, env={environment}")
    
    # Mock instance data
    mock_instances = [
        {
            "id": str(uuid.uuid4()),
            "tenantId": tenant_id or "default-tenant",
            "domainId": str(uuid.uuid4()),
            "teamId": str(uuid.uuid4()),
            "specificationId": str(uuid.uuid4()),
            "instanceId": "qa_fintech_ontology_dev_001",
            "name": "QA FinTech Ontology - Development",
            "displayName": "Dev FinTech QA Ontology",
            "description": "Development instance of QA FinTech ontology",
            "deploymentEnvironment": "DEVELOPMENT",
            "deploymentRegion": "us-east-1",
            "deploymentPlatform": "AWS",
            "status": "RUNNING",
            "healthStatus": "HEALTHY",
            "conceptCount": 456,
            "relationshipCount": 789,
            "axiomCount": 234,
            "accessUrl": "https://ontology-dev.phtn.ai/qa-fintech",
            "sparqlEndpoint": "https://ontology-dev.phtn.ai/qa-fintech/sparql",
            "apiEndpoint": "https://ontology-dev.phtn.ai/qa-fintech/api/v1",
            "created": datetime.now()
        },
        {
            "id": str(uuid.uuid4()),
            "tenantId": tenant_id or "default-tenant",
            "domainId": str(uuid.uuid4()),
            "teamId": str(uuid.uuid4()),
            "specificationId": str(uuid.uuid4()),
            "instanceId": "agent_coordination_ontology_prod_001",
            "name": "Agent Coordination Ontology - Production",
            "displayName": "Prod Agent Coordination",
            "description": "Production instance for agent coordination ontology",
            "deploymentEnvironment": "PRODUCTION",
            "deploymentRegion": "us-east-1",
            "deploymentPlatform": "AWS",
            "status": "RUNNING",
            "healthStatus": "HEALTHY",
            "conceptCount": 234,
            "relationshipCount": 567,
            "axiomCount": 123,
            "accessUrl": "https://ontology.phtn.ai/agent-coordination",
            "sparqlEndpoint": "https://ontology.phtn.ai/agent-coordination/sparql",
            "apiEndpoint": "https://ontology.phtn.ai/agent-coordination/api/v1",
            "created": datetime.now()
        }
    ]
    
    # Apply filters
    filtered_instances = mock_instances
    if environment:
        filtered_instances = [i for i in filtered_instances if i["deploymentEnvironment"].lower() == environment.lower()]
    if status:
        filtered_instances = [i for i in filtered_instances if i["status"].lower() == status.lower()]
    if health_status:
        filtered_instances = [i for i in filtered_instances if i["healthStatus"].lower() == health_status.lower()]
    
    return filtered_instances[:limit]

@router.get("/hierarchy", summary="Get Ontology Hierarchy")
async def get_ontology_hierarchy(
    tenant_id: Optional[str] = Query(None, description="Filter by tenant ID"),
    root_id: Optional[str] = Query(None, description="Start from specific root")
):
    """Get hierarchical view of ontology catalog"""
    
    logger.info(f"Fetching ontology hierarchy: tenant={tenant_id}, root={root_id}")
    
    # Mock hierarchical data
    hierarchy = {
        "root": {
            "id": str(uuid.uuid4()),
            "ontologyId": "root_ontology",
            "name": "PHTN Ontology Root",
            "level": 0,
            "children": [
                {
                    "id": str(uuid.uuid4()),
                    "ontologyId": "agent_management_ontology",
                    "name": "Agent Management",
                    "level": 1,
                    "children": [
                        {
                            "id": str(uuid.uuid4()),
                            "ontologyId": "skill_taxonomy",
                            "name": "Skill Taxonomy",
                            "level": 2,
                            "children": []
                        },
                        {
                            "id": str(uuid.uuid4()),
                            "ontologyId": "team_structure",
                            "name": "Team Structure",
                            "level": 2,
                            "children": []
                        }
                    ]
                },
                {
                    "id": str(uuid.uuid4()),
                    "ontologyId": "domain_knowledge",
                    "name": "Domain Knowledge",
                    "level": 1,
                    "children": [
                        {
                            "id": str(uuid.uuid4()),
                            "ontologyId": "fintech_domain",
                            "name": "FinTech Domain",
                            "level": 2,
                            "children": []
                        },
                        {
                            "id": str(uuid.uuid4()),
                            "ontologyId": "healthcare_domain",
                            "name": "Healthcare Domain", 
                            "level": 2,
                            "children": []
                        }
                    ]
                }
            ]
        },
        "metadata": {
            "total_nodes": 7,
            "max_depth": 2,
            "total_categories": 5,
            "total_ontologies": 2
        },
        "timestamp": datetime.now().isoformat()
    }
    
    return hierarchy

@router.get("/search", summary="Search Ontology Catalog")
async def search_ontology_catalog(
    query: str = Query(..., description="Search query"),
    ontology_category: Optional[str] = Query(None, description="Filter by ontology category"),
    item_type: Optional[str] = Query(None, description="Filter by item type"),
    limit: int = Query(20, ge=1, le=100, description="Limit results")
):
    """Search ontology catalog with semantic matching"""
    
    logger.info(f"Searching ontology catalog: query='{query}', category={ontology_category}")
    
    # Mock search results
    search_results = [
        {
            "ontology_id": "agent_management_ontology",
            "name": "Agent Management Ontology",
            "description": "Comprehensive ontology for AI agent management",
            "category": "BUSINESS",
            "relevance_score": 0.94,
            "match_reasons": ["Direct domain match", "High conceptual overlap"]
        },
        {
            "ontology_id": "skill_taxonomy_ontology",
            "name": "Skill Taxonomy Ontology",
            "description": "Professional skills classification system",
            "category": "TECHNICAL",
            "relevance_score": 0.87,
            "match_reasons": ["Related to agent capabilities", "Skill classification relevance"]
        }
    ]
    
    return {
        "query": query,
        "results": search_results[:limit],
        "total_results": len(search_results),
        "search_timestamp": datetime.now().isoformat()
    }

@router.get("/stats", summary="Get Ontology Catalog Statistics")
async def get_ontology_catalog_stats():
    """Get comprehensive statistics about the ontology catalog"""
    
    stats = {
        "catalog_overview": {
            "total_ontologies": 67,
            "total_categories": 23,
            "total_templates": 45,
            "total_specifications": 123,
            "total_instances": 89
        },
        "by_category": {
            "BUSINESS": 23,
            "TECHNICAL": 34,
            "SCIENTIFIC": 10
        },
        "by_type": {
            "DOMAIN_ONTOLOGY": 34,
            "UPPER_ONTOLOGY": 12,
            "APPLICATION_ONTOLOGY": 21
        },
        "deployment_stats": {
            "by_environment": {
                "DEVELOPMENT": 45,
                "STAGING": 23,
                "PRODUCTION": 21
            },
            "by_health": {
                "HEALTHY": 76,
                "WARNING": 8,
                "CRITICAL": 3,
                "UNKNOWN": 2
            }
        },
        "complexity_metrics": {
            "average_concept_count": 345,
            "average_relationship_count": 567,
            "average_axiom_count": 123,
            "most_complex": {
                "ontology_id": "enterprise_knowledge_ontology",
                "concept_count": 1234,
                "relationship_count": 2345
            }
        },
        "usage_patterns": {
            "most_used_ontologies": [
                {"ontology_id": "agent_management_ontology", "usage_count": 234},
                {"ontology_id": "skill_taxonomy_ontology", "usage_count": 189},
                {"ontology_id": "organizational_context_ontology", "usage_count": 156}
            ],
            "query_performance": {
                "average_query_time_ms": 45,
                "total_queries_today": 1234,
                "cache_hit_rate": 0.78
            }
        },
        "quality_metrics": {
            "average_quality_score": 3.8,
            "validated_ontologies": 67,
            "pending_validation": 12
        },
        "last_updated": datetime.now().isoformat()
    }
    
    return stats

