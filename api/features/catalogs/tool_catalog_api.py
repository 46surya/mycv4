"""
Tool Catalog REST API
Comprehensive API for managing tool catalog, templates, specifications, and instances.
"""

from fastapi import APIRouter, HTTPException, Query, Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid

from utils.telemetry import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/v1/catalogs/tools", tags=["Tool Catalog"])

# Pydantic Models
class ToolCatalogItem(BaseModel):
    id: str
    tenantId: str
    toolId: str
    name: str
    category: str
    subCategory: Optional[str] = None
    toolType: str
    description: Optional[str] = None
    version: str = "1.0.0"
    status: str = "ACTIVE"
    apiEndpoint: Optional[str] = None
    documentation: Optional[str] = None
    configuration: Dict[str, Any] = {}
    metadata: Dict[str, Any] = {}
    created: datetime

class ToolSpecification(BaseModel):
    id: str
    tenantId: str
    domainId: str
    teamId: str
    catalogItemId: str
    specificationId: str
    name: str
    description: Optional[str] = None
    toolType: str
    integrationConfig: Dict[str, Any] = {}
    authenticationConfig: Dict[str, Any] = {}
    usageRules: Dict[str, Any] = {}
    status: str = "DRAFT"
    created: datetime

class CreateToolSpecificationRequest(BaseModel):
    name: str = Field(..., description="Tool specification name")
    description: Optional[str] = Field(None, description="Tool description")
    toolType: str = Field(..., description="Type of tool")
    integrationConfig: Dict[str, Any] = Field(default={}, description="Integration configuration")
    authenticationConfig: Dict[str, Any] = Field(default={}, description="Authentication setup")
    usageRules: Dict[str, Any] = Field(default={}, description="Usage rules and limits")

# API Endpoints

@router.get("/", summary="Get Tool Catalog", response_model=List[ToolCatalogItem])
async def get_tool_catalog(
    tenant_id: Optional[str] = Query(None, description="Filter by tenant ID"),
    category: Optional[str] = Query(None, description="Filter by category"),
    tool_type: Optional[str] = Query(None, description="Filter by tool type"),
    status: Optional[str] = Query("ACTIVE", description="Filter by status"),
    limit: int = Query(50, ge=1, le=1000, description="Limit number of results"),
    offset: int = Query(0, ge=0, description="Offset for pagination")
):
    """Get tool catalog with filtering and pagination"""
    
    logger.info(f"Fetching tool catalog: tenant={tenant_id}, category={category}, type={tool_type}")
    
    # Mock tool catalog data
    mock_tools = [
        {
            "id": str(uuid.uuid4()),
            "tenantId": tenant_id or "default-tenant",
            "toolId": "selenium_webdriver",
            "name": "Selenium WebDriver",
            "category": "TESTING",
            "subCategory": "Web Automation",
            "toolType": "automation_framework",
            "description": "Browser automation framework for web testing",
            "version": "4.15.0",
            "status": "ACTIVE",
            "apiEndpoint": "https://selenium-python.readthedocs.io/",
            "documentation": "https://selenium-python.readthedocs.io/",
            "configuration": {
                "supported_browsers": ["chrome", "firefox", "safari", "edge"],
                "programming_languages": ["python", "java", "javascript", "c#"],
                "features": ["cross_browser", "parallel_execution", "headless_mode"]
            },
            "metadata": {
                "tags": ["testing", "automation", "web", "browser"],
                "popularity_score": 0.98,
                "integration_complexity": "MEDIUM"
            },
            "created": datetime.now()
        },
        {
            "id": str(uuid.uuid4()),
            "tenantId": tenant_id or "default-tenant",
            "toolId": "postman_api",
            "name": "Postman API Testing",
            "category": "TESTING",
            "subCategory": "API Testing",
            "toolType": "api_testing_platform",
            "description": "Comprehensive API development and testing platform",
            "version": "10.18.0",
            "status": "ACTIVE",
            "apiEndpoint": "https://api.postman.com/",
            "documentation": "https://learning.postman.com/docs/",
            "configuration": {
                "features": ["api_testing", "collection_management", "environment_variables", "automated_testing"],
                "integrations": ["jenkins", "github", "slack", "jira"],
                "authentication": ["oauth2", "api_key", "basic_auth"]
            },
            "metadata": {
                "tags": ["api", "testing", "automation", "collaboration"],
                "popularity_score": 0.94,
                "integration_complexity": "LOW"
            },
            "created": datetime.now()
        },
        {
            "id": str(uuid.uuid4()),
            "tenantId": tenant_id or "default-tenant", 
            "toolId": "jenkins_ci",
            "name": "Jenkins CI/CD",
            "category": "DEVOPS",
            "subCategory": "CI/CD Pipeline",
            "toolType": "continuous_integration",
            "description": "Open source automation server for CI/CD pipelines",
            "version": "2.426.1",
            "status": "ACTIVE",
            "apiEndpoint": "https://jenkins.io/doc/book/using/remote-access-api/",
            "documentation": "https://jenkins.io/doc/",
            "configuration": {
                "pipeline_types": ["declarative", "scripted", "multibranch"],
                "integrations": ["git", "docker", "kubernetes", "aws", "azure"],
                "plugins": ["blue_ocean", "pipeline", "git", "docker"]
            },
            "metadata": {
                "tags": ["cicd", "devops", "automation", "pipeline"],
                "popularity_score": 0.89,
                "integration_complexity": "HIGH"
            },
            "created": datetime.now()
        }
    ]
    
    # Apply filters
    filtered_tools = mock_tools
    if category:
        filtered_tools = [t for t in filtered_tools if t["category"].lower() == category.lower()]
    if tool_type:
        filtered_tools = [t for t in filtered_tools if t["toolType"].lower() == tool_type.lower()]
    if status:
        filtered_tools = [t for t in filtered_tools if t["status"].lower() == status.lower()]
    
    # Apply pagination
    paginated_tools = filtered_tools[offset:offset + limit]
    
    return paginated_tools

@router.get("/{tool_id}", summary="Get Tool by ID", response_model=ToolCatalogItem)
async def get_tool_by_id(tool_id: str = Path(..., description="Tool ID")):
    """Get specific tool by ID"""
    
    logger.info(f"Fetching tool: {tool_id}")
    
    # Mock tool data
    mock_tool = {
        "id": str(uuid.uuid4()),
        "tenantId": "default-tenant",
        "toolId": tool_id,
        "name": "Selenium WebDriver",
        "category": "TESTING",
        "subCategory": "Web Automation",
        "toolType": "automation_framework",
        "description": "Browser automation framework for web testing",
        "version": "4.15.0",
        "status": "ACTIVE",
        "apiEndpoint": "https://selenium-python.readthedocs.io/",
        "documentation": "https://selenium-python.readthedocs.io/",
        "configuration": {
            "supported_browsers": ["chrome", "firefox", "safari"],
            "programming_languages": ["python", "java", "javascript"]
        },
        "metadata": {
            "tags": ["testing", "automation", "web"],
            "popularity_score": 0.98
        },
        "created": datetime.now()
    }
    
    return mock_tool

@router.get("/categories", summary="Get Tool Categories")
async def get_tool_categories():
    """Get all tool categories and subcategories"""
    
    categories = {
        "TESTING": {
            "description": "Testing and quality assurance tools",
            "subcategories": [
                "Web Automation",
                "API Testing",
                "Performance Testing",
                "Security Testing",
                "Mobile Testing"
            ]
        },
        "DEVELOPMENT": {
            "description": "Software development tools",
            "subcategories": [
                "IDEs",
                "Version Control",
                "Code Analysis",
                "Documentation",
                "Debugging"
            ]
        },
        "DEVOPS": {
            "description": "DevOps and infrastructure tools",
            "subcategories": [
                "CI/CD Pipeline",
                "Container Management",
                "Infrastructure as Code",
                "Monitoring",
                "Deployment"
            ]
        },
        "DATA": {
            "description": "Data processing and analytics tools",
            "subcategories": [
                "Data Processing",
                "Analytics",
                "Visualization",
                "ETL",
                "Machine Learning"
            ]
        }
    }
    
    return {
        "categories": categories,
        "total_categories": len(categories),
        "timestamp": datetime.now().isoformat()
    }

@router.get("/search", summary="Search Tool Catalog")
async def search_tool_catalog(
    query: str = Query(..., description="Search query"),
    category: Optional[str] = Query(None, description="Filter by category"),
    tool_type: Optional[str] = Query(None, description="Filter by tool type"),
    limit: int = Query(20, ge=1, le=100, description="Limit results")
):
    """Search tool catalog with semantic matching"""
    
    logger.info(f"Searching tool catalog: query='{query}', category={category}")
    
    # Mock search results
    search_results = [
        {
            "tool_id": "selenium_webdriver",
            "name": "Selenium WebDriver",
            "description": "Browser automation framework for web testing",
            "category": "TESTING",
            "relevance_score": 0.96,
            "match_reasons": ["Direct match for automation tools", "High usage in QA workflows"]
        },
        {
            "tool_id": "cypress_testing",
            "name": "Cypress Testing Framework", 
            "description": "Modern web testing framework with real browser testing",
            "category": "TESTING",
            "relevance_score": 0.89,
            "match_reasons": ["Alternative web testing solution", "Modern testing approach"]
        }
    ]
    
    # Apply filters
    if category:
        search_results = [r for r in search_results if r["category"].lower() == category.lower()]
    
    search_results = search_results[:limit]
    
    return {
        "query": query,
        "results": search_results,
        "total_results": len(search_results),
        "search_timestamp": datetime.now().isoformat()
    }

@router.get("/stats", summary="Get Tool Catalog Statistics") 
async def get_tool_catalog_stats():
    """Get comprehensive statistics about the tool catalog"""
    
    stats = {
        "total_tools": 234,
        "by_category": {
            "TESTING": 67,
            "DEVELOPMENT": 89,
            "DEVOPS": 45,
            "DATA": 33
        },
        "by_status": {
            "ACTIVE": 198,
            "DEPRECATED": 23,
            "BETA": 13
        },
        "integration_stats": {
            "total_integrations": 456,
            "most_integrated": [
                {"tool": "jenkins_ci", "integration_count": 89},
                {"tool": "github_actions", "integration_count": 76},
                {"tool": "docker_container", "integration_count": 67}
            ]
        },
        "usage_metrics": {
            "most_popular_tools": [
                {"tool_id": "selenium_webdriver", "usage_count": 234},
                {"tool_id": "postman_api", "usage_count": 198},
                {"tool_id": "jenkins_ci", "usage_count": 176}
            ]
        },
        "last_updated": datetime.now().isoformat()
    }
    
    return stats

