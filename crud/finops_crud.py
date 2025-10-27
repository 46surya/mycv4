from sqlalchemy.orm import Session
from sqlalchemy import func, desc, and_
from app.models.finops_dashboard import FinopsDashboard
from app.schemas.finops_dashboard import FinopsDashboardCreate, FinopsDashboardUpdate
from typing import List, Optional
from uuid import UUID
from datetime import datetime, timedelta
from decimal import Decimal

def create_finops_event(db: Session, event: FinopsDashboardCreate) -> FinopsDashboard:
    """Create a new finops dashboard event"""
    db_event = FinopsDashboard(**event.dict())
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return db_event

def get_finops_event_by_id(db: Session, call_id: UUID) -> Optional[FinopsDashboard]:
    """Get a finops event by call_id"""
    return db.query(FinopsDashboard).filter(FinopsDashboard.call_id == call_id).first()

def get_finops_events_by_user(db: Session, user_id: UUID) -> List[FinopsDashboard]:
    """Get all finops events for a specific user"""
    return db.query(FinopsDashboard).filter(FinopsDashboard.user_id == user_id).all()

def get_finops_events_by_session(db: Session, session_id: UUID) -> List[FinopsDashboard]:
    """Get all finops events for a specific session"""
    return db.query(FinopsDashboard).filter(FinopsDashboard.session_id == session_id).all()

def get_finops_events_by_agent(db: Session, agent_name: str, skip: int = 0, limit: int = 100) -> List[FinopsDashboard]:
    """Get all finops events for a specific agent"""
    return db.query(FinopsDashboard).filter(FinopsDashboard.agent_name == agent_name).offset(skip).limit(limit).all()

def get_finops_events_by_api(db: Session, api_name: str, skip: int = 0, limit: int = 100) -> List[FinopsDashboard]:
    """Get all finops events for a specific API"""
    return db.query(FinopsDashboard).filter(FinopsDashboard.api_name == api_name).offset(skip).limit(limit).all()

def get_finops_events_by_date_range(db: Session, start_date: datetime, end_date: datetime, skip: int = 0, limit: int = 100) -> List[FinopsDashboard]:
    """Get finops events within a date range"""
    return db.query(FinopsDashboard).filter(
        and_(
            FinopsDashboard.created_at >= start_date,
            FinopsDashboard.created_at <= end_date
        )
    ).offset(skip).limit(limit).all()

def get_all_finops_events(db: Session, skip: int = 0, limit: int = 100) -> List[FinopsDashboard]:
    """Get all finops events with pagination"""
    return db.query(FinopsDashboard).offset(skip).limit(limit).all()

def update_finops_event(db: Session, call_id: UUID, event_update: FinopsDashboardUpdate) -> Optional[FinopsDashboard]:
    """Update a finops event"""
    db_event = db.query(FinopsDashboard).filter(FinopsDashboard.call_id == call_id).first()
    if not db_event:
        return None
    
    update_data = event_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_event, field, value)
    
    db.commit()
    db.refresh(db_event)
    return db_event

def delete_finops_event(db: Session, call_id: UUID) -> bool:
    """Delete a finops event"""
    db_event = db.query(FinopsDashboard).filter(FinopsDashboard.call_id == call_id).first()
    if not db_event:
        return False
    
    db.delete(db_event)
    db.commit()
    return True

def get_finops_stats(db: Session, user_id: Optional[UUID] = None, start_date: Optional[datetime] = None, end_date: Optional[datetime] = None) -> dict:
    """Get comprehensive finops statistics"""
    query = db.query(FinopsDashboard)
    
    # Apply filters
    if user_id:
        query = query.filter(FinopsDashboard.user_id == user_id)
    if start_date:
        query = query.filter(FinopsDashboard.created_at >= start_date)
    if end_date:
        query = query.filter(FinopsDashboard.created_at <= end_date)
    
    # Basic stats
    total_calls = query.count()
    total_tokens = query.with_entities(func.sum(FinopsDashboard.tokens_used)).scalar() or 0
    total_cost = query.with_entities(func.sum(FinopsDashboard.cost_usd)).scalar() or Decimal('0')
    avg_response_time = query.with_entities(func.avg(FinopsDashboard.response_time_ms)).scalar() or 0
    
    # Success rate (assuming 2xx status codes are successful)
    successful_calls = query.filter(FinopsDashboard.status_code.between(200, 299)).count()
    success_rate = (successful_calls / total_calls * 100) if total_calls > 0 else 0
    
    # Top APIs
    top_apis = query.with_entities(
        FinopsDashboard.api_name,
        func.count(FinopsDashboard.call_id).label('call_count'),
        func.sum(FinopsDashboard.cost_usd).label('total_cost')
    ).group_by(FinopsDashboard.api_name).order_by(desc('call_count')).limit(10).all()
    
    # Top models
    top_models = query.with_entities(
        FinopsDashboard.model_name,
        func.count(FinopsDashboard.call_id).label('call_count'),
        func.sum(FinopsDashboard.cost_usd).label('total_cost')
    ).filter(FinopsDashboard.model_name.isnot(None)).group_by(FinopsDashboard.model_name).order_by(desc('call_count')).limit(10).all()
    
    # Cost by agent
    cost_by_agent = query.with_entities(
        FinopsDashboard.agent_name,
        func.count(FinopsDashboard.call_id).label('call_count'),
        func.sum(FinopsDashboard.cost_usd).label('total_cost')
    ).filter(FinopsDashboard.agent_name.isnot(None)).group_by(FinopsDashboard.agent_name).order_by(desc('total_cost')).limit(10).all()
    
    # Cost by region
    cost_by_region = query.with_entities(
        FinopsDashboard.region,
        func.count(FinopsDashboard.call_id).label('call_count'),
        func.sum(FinopsDashboard.cost_usd).label('total_cost')
    ).filter(FinopsDashboard.region.isnot(None)).group_by(FinopsDashboard.region).order_by(desc('total_cost')).limit(10).all()
    
    return {
        "total_calls": total_calls,
        "total_tokens": total_tokens,
        "total_cost_usd": float(total_cost),
        "avg_response_time_ms": float(avg_response_time),
        "success_rate": float(success_rate),
        "top_apis": [{"api_name": api[0], "call_count": api[1], "total_cost": float(api[2] or 0)} for api in top_apis],
        "top_models": [{"model_name": model[0], "call_count": model[1], "total_cost": float(model[2] or 0)} for model in top_models],
        "cost_by_agent": [{"agent_name": agent[0], "call_count": agent[1], "total_cost": float(agent[2] or 0)} for agent in cost_by_agent],
        "cost_by_region": [{"region": region[0], "call_count": region[1], "total_cost": float(region[2] or 0)} for region in cost_by_region]
    }

def get_finops_events_by_filters(
    db: Session,
    user_id: Optional[UUID] = None,
    agent_name: Optional[str] = None,
    api_name: Optional[str] = None,
    model_name: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    skip: int = 0,
    limit: int = 100
) -> List[FinopsDashboard]:
    """Get finops events with multiple filters"""
    query = db.query(FinopsDashboard)
    
    if user_id:
        query = query.filter(FinopsDashboard.user_id == user_id)
    if agent_name:
        query = query.filter(FinopsDashboard.agent_name == agent_name)
    if api_name:
        query = query.filter(FinopsDashboard.api_name == api_name)
    if model_name:
        query = query.filter(FinopsDashboard.model_name == model_name)
    if start_date:
        query = query.filter(FinopsDashboard.created_at >= start_date)
    if end_date:
        query = query.filter(FinopsDashboard.created_at <= end_date)
    
    return query.order_by(desc(FinopsDashboard.created_at)).offset(skip).limit(limit).all()

