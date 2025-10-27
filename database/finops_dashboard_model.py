"""
FinOps Dashboard Models for PHTN AI Middleware Core.
Integrated from phtnai-api project without logic changes.
"""

from sqlalchemy import Column, String, Integer, Numeric, TIMESTAMP, ForeignKey, BigInteger
from sqlalchemy.dialects.postgresql import UUID, INET
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import uuid

from database.database import Base

class FinopsDashboard(Base):
    __tablename__ = "agent_events"

    call_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("user_profile.id", ondelete="CASCADE"), nullable=False)
    session_id = Column(UUID(as_uuid=True), nullable=False)
    api_name = Column(String(200), nullable=False)
    model_name = Column(String(100), nullable=True)
    tokens_used = Column(Integer, nullable=False, default=0)
    prompt_tokens = Column(Integer, nullable=True)
    completion_tokens = Column(Integer, nullable=True)
    cost_usd = Column(Numeric(10, 4), nullable=True)
    agent_name = Column(String, nullable=True)
    cost_input = Column(Numeric(10, 4), nullable=True)
    cost_output = Column(Numeric(10, 4), nullable=True)
    status_code = Column(Integer, nullable=True)
    response_time_ms = Column(Integer, nullable=True)
    request_size_bytes = Column(BigInteger, nullable=True)
    response_size_bytes = Column(BigInteger, nullable=True)
    ip_address = Column(INET, nullable=True)
    region = Column(String(50), nullable=True)
    created_at = Column(TIMESTAMP, server_default=func.now())

    # Note: UserProfile relationship commented out as the table may not exist yet
    # Uncomment when UserProfile model is available
    # user = relationship("UserProfile", back_populates="agent_events")
