"""
Multi-Tenant Application Starter
From Chapter 9: Multi-Tenant Architecture

Demonstrates tenant isolation with middleware and database filtering.
"""

from fastapi import FastAPI, Depends, HTTPException, Request
from sqlalchemy import Column, String, ForeignKey, create_engine
from sqlalchemy.orm import declarative_base, Session, sessionmaker
from pydantic import BaseModel
from typing import Optional
from contextvars import ContextVar
import uuid

app = FastAPI(title="Multi-Tenant Starter")

# Database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./multitenant.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# Context variable for tenant
current_tenant_id: ContextVar[Optional[str]] = ContextVar("current_tenant_id", default=None)


# Models
class Tenant(Base):
    __tablename__ = "tenants"
    tenant_id = Column(String, primary_key=True)
    name = Column(String, unique=True)


class Project(Base):
    __tablename__ = "projects"
    project_id = Column(String, primary_key=True)
    tenant_id = Column(String, ForeignKey("tenants.tenant_id"))
    name = Column(String)


# Create tables
Base.metadata.create_all(bind=engine)


# Pydantic schemas
class TenantCreate(BaseModel):
    name: str


class TenantResponse(BaseModel):
    tenant_id: str
    name: str


class ProjectCreate(BaseModel):
    name: str


class ProjectResponse(BaseModel):
    project_id: str
    tenant_id: str
    name: str


# Dependencies
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_tenant_id() -> str:
    """Get current tenant ID from context"""
    tenant_id = current_tenant_id.get()
    if not tenant_id:
        raise HTTPException(status_code=400, detail="No tenant context")
    return tenant_id


# Middleware
@app.middleware("http")
async def tenant_middleware(request: Request, call_next):
    """Extract tenant from header and set in context"""
    # Skip for tenant creation endpoints
    if request.url.path == "/tenants" and request.method == "POST":
        return await call_next(request)
    
    # Get tenant from header
    tenant_id = request.headers.get("X-Tenant-ID")
    
    if tenant_id:
        # Verify tenant exists
        db = SessionLocal()
        try:
            tenant = db.query(Tenant).filter(Tenant.tenant_id == tenant_id).first()
            if not tenant:
                return HTTPException(status_code=404, detail="Tenant not found")
        finally:
            db.close()
        
        # Set in context
        current_tenant_id.set(tenant_id)
    
    response = await call_next(request)
    return response


# Tenant routes
@app.post("/tenants", response_model=TenantResponse, status_code=201)
async def create_tenant(tenant_data: TenantCreate, db: Session = Depends(get_db)):
    """Create new tenant (no tenant context required)"""
    # Check if tenant name exists
    existing = db.query(Tenant).filter(Tenant.name == tenant_data.name).first()
    if existing:
        raise HTTPException(status_code=409, detail="Tenant name already exists")
    
    # Create tenant
    tenant_id = str(uuid.uuid4())
    tenant = Tenant(tenant_id=tenant_id, name=tenant_data.name)
    
    db.add(tenant)
    db.commit()
    db.refresh(tenant)
    
    return TenantResponse(tenant_id=tenant.tenant_id, name=tenant.name)


@app.get("/tenants", response_model=list[TenantResponse])
async def list_tenants(db: Session = Depends(get_db)):
    """List all tenants (admin endpoint)"""
    tenants = db.query(Tenant).all()
    return [TenantResponse(tenant_id=t.tenant_id, name=t.name) for t in tenants]


# Project routes (tenant-scoped)
@app.post("/projects", response_model=ProjectResponse, status_code=201)
async def create_project(
    project_data: ProjectCreate,
    db: Session = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant_id)
):
    """Create project (automatically scoped to current tenant)"""
    project_id = str(uuid.uuid4())
    
    project = Project(
        project_id=project_id,
        tenant_id=tenant_id,  # Always use current tenant
        name=project_data.name
    )
    
    db.add(project)
    db.commit()
    db.refresh(project)
    
    return ProjectResponse(
        project_id=project.project_id,
        tenant_id=project.tenant_id,
        name=project.name
    )


@app.get("/projects", response_model=list[ProjectResponse])
async def list_projects(
    db: Session = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant_id)
):
    """List projects (only for current tenant)"""
    projects = db.query(Project).filter(
        Project.tenant_id == tenant_id  # Tenant isolation!
    ).all()
    
    return [
        ProjectResponse(
            project_id=p.project_id,
            tenant_id=p.tenant_id,
            name=p.name
        )
        for p in projects
    ]


@app.get("/projects/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: str,
    db: Session = Depends(get_db),
    tenant_id: str = Depends(get_current_tenant_id)
):
    """Get specific project (tenant-scoped)"""
    project = db.query(Project).filter(
        Project.project_id == project_id,
        Project.tenant_id == tenant_id  # Tenant isolation!
    ).first()
    
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    return ProjectResponse(
        project_id=project.project_id,
        tenant_id=project.tenant_id,
        name=project.name
    )


@app.get("/")
async def root():
    return {
        "message": "Multi-Tenant API",
        "usage": {
            "1": "Create tenant: POST /tenants",
            "2": "Set header: X-Tenant-ID: {tenant_id}",
            "3": "Create project: POST /projects (scoped to tenant)",
            "4": "List projects: GET /projects (only see your tenant's)"
        }
    }


# Run with: uvicorn main:app --reload
