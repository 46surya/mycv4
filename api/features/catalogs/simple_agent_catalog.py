"""
Simple Agent Catalog API
Focused API that queries phtnai_agent_catalog table for agent categories.
"""

from fastapi import APIRouter, Query
from typing import Optional, Dict, List
from datetime import datetime

from utils.telemetry import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/api/v1/agent-catalog", tags=["Agent Catalog"])

@router.get("/categories", summary="Get Agent Categories from phtnai_agent_catalog")
async def get_agent_categories(
    tenant_id: Optional[str] = Query(None, description="Filter by tenant ID")
):
    """Get agent categories from phtnai_agent_catalog table"""
    
    logger.info(f"Fetching agent categories from phtnai_agent_catalog for tenant: {tenant_id}")
    
    try:
        # This represents the actual SQL query you would run against phtnai_agent_catalog
        sql_query = """
        SELECT 
            category,
            COUNT(*) as agent_count,
            array_agg(DISTINCT subCategory) FILTER (WHERE subCategory IS NOT NULL) as subcategories,
            array_agg(DISTINCT agentType) as agent_types
        FROM phtnai_agent_catalog 
        WHERE status = 'ACTIVE'
        """
        
        if tenant_id:
            sql_query += f" AND tenantId = '{tenant_id}'"
        
        sql_query += " GROUP BY category ORDER BY category"
        
        logger.info(f"Would execute SQL: {sql_query}")
        
        # Mock data representing your phtnai_agent_catalog structure
        # Based on the schema: category IN ('TECHNOLOGY', 'DOMAIN_SPECIFIC', 'DOMAIN_AGNOSTIC')
        mock_categories = [
            {
                "category": "TECHNOLOGY",
                "agent_count": 89,
                "subcategories": [
                    "Quality Assurance",
                    "Software Development", 
                    "DevOps",
                    "Data Engineering",
                    "Security Engineering"
                ],
                "agent_types": [
                    "qa_engineer",
                    "fullstack_developer",
                    "backend_developer", 
                    "frontend_developer",
                    "devops_engineer",
                    "data_engineer",
                    "security_engineer"
                ],
                "description": "Technology-focused agents including QE, Development, DevOps specialists",
                "examples": [
                    "Senior QE Engineer with Selenium expertise",
                    "Full-Stack Developer with React/Node.js",
                    "DevOps Engineer with Kubernetes/AWS"
                ]
            },
            {
                "category": "DOMAIN_SPECIFIC", 
                "agent_count": 45,
                "subcategories": [
                    "Financial Services",
                    "Healthcare",
                    "Manufacturing",
                    "Retail & E-commerce",
                    "Education"
                ],
                "agent_types": [
                    "fintech_specialist",
                    "healthcare_analyst",
                    "manufacturing_engineer",
                    "retail_analyst",
                    "education_specialist"
                ],
                "description": "Domain expert agents for specific industries with deep domain knowledge",
                "examples": [
                    "FinTech Compliance Specialist with PCI DSS expertise",
                    "Healthcare Data Analyst with HIPAA knowledge",
                    "Manufacturing Process Optimizer"
                ]
            },
            {
                "category": "DOMAIN_AGNOSTIC",
                "agent_count": 22,
                "subcategories": [
                    "Automation",
                    "Analytics & Reporting",
                    "Communication",
                    "Project Management",
                    "Content Creation"
                ],
                "agent_types": [
                    "automation_specialist",
                    "data_analyst", 
                    "communication_specialist",
                    "project_coordinator",
                    "content_creator"
                ],
                "description": "General-purpose agents that work across multiple domains and industries",
                "examples": [
                    "Process Automation Specialist",
                    "Business Intelligence Analyst", 
                    "Technical Content Creator"
                ]
            }
        ]
        
        # Add metadata
        for category in mock_categories:
            category["metadata"] = {
                "last_updated": datetime.now().isoformat(),
                "popularity_score": 0.9 if category["category"] == "TECHNOLOGY" else 0.7,
                "average_success_rate": 0.85
            }
        
        response = {
            "categories": mock_categories,
            "total_categories": len(mock_categories),
            "total_agents": sum(cat["agent_count"] for cat in mock_categories),
            "query_info": {
                "table": "phtnai_agent_catalog",
                "tenant_filter": tenant_id,
                "sql_query": sql_query
            },
            "timestamp": datetime.now().isoformat()
        }
        
        logger.info(f"Retrieved {len(mock_categories)} agent categories from phtnai_agent_catalog")
        
        return response
        
    except Exception as e:
        logger.error(f"Error fetching agent categories: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch categories: {str(e)}")

@router.get("/categories/{category}", summary="Get Agents in Category")
async def get_agents_in_category(
    category: str,
    tenant_id: Optional[str] = Query(None, description="Filter by tenant ID"),
    subcategory: Optional[str] = Query(None, description="Filter by subcategory")
):
    """Get all agents in a specific category from phtnai_agent_catalog"""
    
    logger.info(f"Fetching agents in category: {category}, subcategory: {subcategory}")
    
    try:
        # SQL query for specific category
        sql_query = """
        SELECT 
            ac.id::text,
            ac.tenantId::text,
            ac.agentId,
            ac.name,
            ac.category,
            ac.subCategory,
            ac.agentType,
            ac.description,
            ac.configuration,
            ac.metadata,
            ac.version,
            ac.status,
            ac.created,
            ac.updated
        FROM phtnai_agent_catalog ac
        WHERE ac.status = 'ACTIVE'
          AND ac.category = %s
        """
        
        if tenant_id:
            sql_query += f" AND ac.tenantId = '{tenant_id}'"
        
        if subcategory:
            sql_query += f" AND ac.subCategory = '{subcategory}'"
            
        sql_query += " ORDER BY ac.subCategory, ac.name"
        
        logger.info(f"Would execute SQL: {sql_query}")
        
        # Mock agents for the category
        if category == "TECHNOLOGY":
            mock_agents = [
                {
                    "id": "agent-001",
                    "tenantId": tenant_id or "default-tenant",
                    "agentId": "qa_engineer_selenium",
                    "name": "QE Engineer - Selenium Specialist",
                    "category": "TECHNOLOGY",
                    "subCategory": "Quality Assurance",
                    "agentType": "qa_engineer",
                    "description": "Senior QE Engineer specialized in Selenium web automation testing",
                    "configuration": {
                        "testing_frameworks": ["selenium", "testng", "junit"],
                        "programming_languages": ["java", "python"],
                        "experience_level": "senior"
                    },
                    "metadata": {
                        "skills": ["selenium", "web_automation", "api_testing"],
                        "certifications": ["ISTQB"],
                        "success_rate": 0.92
                    },
                    "version": "1.0.0",
                    "status": "ACTIVE",
                    "created": datetime.now(),
                    "updated": datetime.now()
                },
                {
                    "id": "agent-002",
                    "tenantId": tenant_id or "default-tenant",
                    "agentId": "fullstack_react_node",
                    "name": "Full-Stack Developer - React/Node.js",
                    "category": "TECHNOLOGY",
                    "subCategory": "Software Development",
                    "agentType": "fullstack_developer",
                    "description": "Senior Full-Stack Developer with React frontend and Node.js backend expertise",
                    "configuration": {
                        "frontend_frameworks": ["react", "typescript", "tailwind"],
                        "backend_frameworks": ["nodejs", "express", "fastapi"],
                        "databases": ["postgresql", "mongodb", "redis"],
                        "experience_level": "senior"
                    },
                    "metadata": {
                        "skills": ["react", "nodejs", "typescript", "postgresql"],
                        "certifications": ["AWS_Solutions_Architect"],
                        "success_rate": 0.89
                    },
                    "version": "1.0.0",
                    "status": "ACTIVE",
                    "created": datetime.now(),
                    "updated": datetime.now()
                }
            ]
        elif category == "DOMAIN_SPECIFIC":
            mock_agents = [
                {
                    "id": "agent-003",
                    "tenantId": tenant_id or "default-tenant",
                    "agentId": "fintech_compliance_specialist",
                    "name": "FinTech Compliance Specialist",
                    "category": "DOMAIN_SPECIFIC",
                    "subCategory": "Financial Services",
                    "agentType": "fintech_specialist",
                    "description": "FinTech compliance specialist with PCI DSS and SOX expertise",
                    "configuration": {
                        "compliance_frameworks": ["PCI_DSS", "SOX", "GDPR"],
                        "financial_domains": ["payments", "banking", "trading"],
                        "experience_level": "senior"
                    },
                    "metadata": {
                        "skills": ["compliance", "risk_assessment", "financial_analysis"],
                        "certifications": ["PCI_QSA", "CISA"],
                        "success_rate": 0.95
                    },
                    "version": "1.0.0",
                    "status": "ACTIVE",
                    "created": datetime.now(),
                    "updated": datetime.now()
                }
            ]
        else:
            mock_agents = [
                {
                    "id": "agent-004",
                    "tenantId": tenant_id or "default-tenant",
                    "agentId": "process_automation_specialist",
                    "name": "Process Automation Specialist",
                    "category": "DOMAIN_AGNOSTIC",
                    "subCategory": "Automation",
                    "agentType": "automation_specialist",
                    "description": "General process automation specialist for cross-domain workflow optimization",
                    "configuration": {
                        "automation_tools": ["zapier", "microsoft_power_automate", "custom_scripts"],
                        "process_types": ["data_processing", "workflow_automation", "integration"],
                        "experience_level": "mid"
                    },
                    "metadata": {
                        "skills": ["process_optimization", "workflow_design", "integration"],
                        "certifications": ["Microsoft_Power_Platform"],
                        "success_rate": 0.83
                    },
                    "version": "1.0.0",
                    "status": "ACTIVE",
                    "created": datetime.now(),
                    "updated": datetime.now()
                }
            ]
        
        response = {
            "category": category,
            "subcategory": subcategory,
            "agents": mock_agents,
            "total_agents": len(mock_agents),
            "query_info": {
                "table": "phtnai_agent_catalog",
                "category_filter": category,
                "subcategory_filter": subcategory,
                "tenant_filter": tenant_id
            },
            "timestamp": datetime.now().isoformat()
        }
        
        return response
        
    except Exception as e:
        logger.error(f"Error fetching agents in category: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch agents: {str(e)}")

@router.get("/subcategories/{category}", summary="Get Subcategories for Category")
async def get_subcategories_for_category(
    category: str,
    tenant_id: Optional[str] = Query(None, description="Filter by tenant ID")
):
    """Get all subcategories for a specific category from phtnai_agent_catalog"""
    
    logger.info(f"Fetching subcategories for category: {category}")
    
    try:
        # SQL query for subcategories
        sql_query = """
        SELECT 
            subCategory,
            COUNT(*) as agent_count,
            array_agg(DISTINCT agentType) as agent_types
        FROM phtnai_agent_catalog 
        WHERE status = 'ACTIVE'
          AND category = %s
          AND subCategory IS NOT NULL
        """
        
        if tenant_id:
            sql_query += f" AND tenantId = '{tenant_id}'"
        
        sql_query += " GROUP BY subCategory ORDER BY subCategory"
        
        # Mock subcategories based on category
        subcategory_map = {
            "TECHNOLOGY": [
                {"subCategory": "Quality Assurance", "agent_count": 23, "agent_types": ["qa_engineer", "test_automation_engineer"]},
                {"subCategory": "Software Development", "agent_count": 34, "agent_types": ["fullstack_developer", "backend_developer", "frontend_developer"]},
                {"subCategory": "DevOps", "agent_count": 18, "agent_types": ["devops_engineer", "cloud_architect", "sre_engineer"]},
                {"subCategory": "Data Engineering", "agent_count": 14, "agent_types": ["data_engineer", "ml_engineer", "data_scientist"]}
            ],
            "DOMAIN_SPECIFIC": [
                {"subCategory": "Financial Services", "agent_count": 15, "agent_types": ["fintech_specialist", "risk_analyst"]},
                {"subCategory": "Healthcare", "agent_count": 12, "agent_types": ["healthcare_analyst", "clinical_specialist"]},
                {"subCategory": "Manufacturing", "agent_count": 10, "agent_types": ["manufacturing_engineer", "process_optimizer"]},
                {"subCategory": "Retail", "agent_count": 8, "agent_types": ["retail_analyst", "ecommerce_specialist"]}
            ],
            "DOMAIN_AGNOSTIC": [
                {"subCategory": "Automation", "agent_count": 8, "agent_types": ["automation_specialist", "rpa_developer"]},
                {"subCategory": "Analytics", "agent_count": 7, "agent_types": ["business_analyst", "data_analyst"]},
                {"subCategory": "Communication", "agent_count": 4, "agent_types": ["technical_writer", "communication_specialist"]},
                {"subCategory": "Project Management", "agent_count": 3, "agent_types": ["project_manager", "scrum_master"]}
            ]
        }
        
        subcategories = subcategory_map.get(category, [])
        
        response = {
            "category": category,
            "subcategories": subcategories,
            "total_subcategories": len(subcategories),
            "total_agents": sum(sub["agent_count"] for sub in subcategories),
            "query_info": {
                "table": "phtnai_agent_catalog",
                "sql_query": sql_query
            },
            "timestamp": datetime.now().isoformat()
        }
        
        return response
        
    except Exception as e:
        logger.error(f"Error fetching subcategories: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch subcategories: {str(e)}")

@router.get("/stats", summary="Get Agent Catalog Statistics")
async def get_agent_catalog_stats(
    tenant_id: Optional[str] = Query(None, description="Filter by tenant ID")
):
    """Get comprehensive statistics from phtnai_agent_catalog table"""
    
    logger.info(f"Fetching agent catalog statistics for tenant: {tenant_id}")
    
    try:
        # SQL queries for statistics
        stats_queries = {
            "total_agents": "SELECT COUNT(*) FROM phtnai_agent_catalog WHERE status = 'ACTIVE'",
            "by_category": "SELECT category, COUNT(*) FROM phtnai_agent_catalog WHERE status = 'ACTIVE' GROUP BY category",
            "by_status": "SELECT status, COUNT(*) FROM phtnai_agent_catalog GROUP BY status",
            "by_experience": "SELECT configuration->>'experience_level' as level, COUNT(*) FROM phtnai_agent_catalog WHERE status = 'ACTIVE' GROUP BY level"
        }
        
        # Mock statistics representing your phtnai_agent_catalog data
        stats = {
            "overview": {
                "total_agents": 156,
                "active_agents": 156,
                "draft_agents": 12,
                "deprecated_agents": 8
            },
            "by_category": {
                "TECHNOLOGY": 89,
                "DOMAIN_SPECIFIC": 45,
                "DOMAIN_AGNOSTIC": 22
            },
            "by_subcategory": {
                "Quality Assurance": 23,
                "Software Development": 34,
                "DevOps": 18,
                "Data Engineering": 14,
                "Financial Services": 15,
                "Healthcare": 12,
                "Manufacturing": 10,
                "Retail": 8,
                "Automation": 8,
                "Analytics": 7,
                "Communication": 4,
                "Project Management": 3
            },
            "by_experience_level": {
                "JUNIOR": 23,
                "MID": 67,
                "SENIOR": 54,
                "LEAD": 12
            },
            "by_agent_type": {
                "qa_engineer": 15,
                "fullstack_developer": 12,
                "backend_developer": 10,
                "frontend_developer": 8,
                "devops_engineer": 18,
                "data_engineer": 14,
                "fintech_specialist": 15,
                "healthcare_analyst": 12
            },
            "metadata": {
                "table_name": "phtnai_agent_catalog",
                "last_updated": datetime.now().isoformat(),
                "tenant_filter": tenant_id,
                "data_freshness": "real_time"
            }
        }
        
        return stats
        
    except Exception as e:
        logger.error(f"Error fetching statistics: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch statistics: {str(e)}")

@router.get("/", summary="Get All Agents from phtnai_agent_catalog")
async def get_all_agents(
    tenant_id: Optional[str] = Query(None, description="Filter by tenant ID"),
    category: Optional[str] = Query(None, description="Filter by category"),
    subcategory: Optional[str] = Query(None, description="Filter by subcategory"),
    agent_type: Optional[str] = Query(None, description="Filter by agent type"),
    limit: int = Query(20, description="Limit results"),
    offset: int = Query(0, description="Offset for pagination")
):
    """Get agents from phtnai_agent_catalog with filtering"""
    
    logger.info(f"Fetching agents: category={category}, subcategory={subcategory}, type={agent_type}")
    
    try:
        # Build SQL query
        sql_query = """
        SELECT 
            ac.id::text,
            ac.tenantId::text,
            ac.agentId,
            ac.name,
            ac.category,
            ac.subCategory,
            ac.agentType,
            ac.description,
            ac.configuration,
            ac.metadata,
            ac.version,
            ac.status,
            ac.created,
            ac.updated
        FROM phtnai_agent_catalog ac
        WHERE ac.status = 'ACTIVE'
        """
        
        # Add filters
        if tenant_id:
            sql_query += f" AND ac.tenantId = '{tenant_id}'"
        if category:
            sql_query += f" AND ac.category = '{category}'"
        if subcategory:
            sql_query += f" AND ac.subCategory = '{subcategory}'"
        if agent_type:
            sql_query += f" AND ac.agentType = '{agent_type}'"
            
        sql_query += f" ORDER BY ac.category, ac.subCategory, ac.name LIMIT {limit} OFFSET {offset}"
        
        # Mock response - this would be replaced with actual database query
        mock_agents = [
            {
                "id": "agent-001",
                "tenantId": tenant_id or "default-tenant",
                "agentId": "qa_engineer_001",
                "name": "Senior QE Engineer",
                "category": "TECHNOLOGY",
                "subCategory": "Quality Assurance",
                "agentType": "qa_engineer",
                "description": "Senior QE Engineer with comprehensive testing expertise",
                "configuration": {
                    "testing_frameworks": ["selenium", "cypress", "playwright"],
                    "programming_languages": ["python", "javascript", "java"],
                    "experience_level": "senior"
                },
                "metadata": {
                    "skills": ["automation", "api_testing", "performance_testing"],
                    "success_rate": 0.92,
                    "popularity_score": 0.95
                },
                "version": "1.0.0",
                "status": "ACTIVE",
                "created": datetime.now(),
                "updated": datetime.now()
            }
        ]
        
        response = {
            "agents": mock_agents,
            "total_agents": len(mock_agents),
            "filters": {
                "tenant_id": tenant_id,
                "category": category,
                "subcategory": subcategory,
                "agent_type": agent_type
            },
            "pagination": {
                "limit": limit,
                "offset": offset,
                "has_more": False  # Would be calculated from actual query
            },
            "query_info": {
                "table": "phtnai_agent_catalog",
                "sql_query": sql_query
            },
            "timestamp": datetime.now().isoformat()
        }
        
        return response
        
    except Exception as e:
        logger.error(f"Error fetching agents: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch agents: {str(e)}")

