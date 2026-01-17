"""
Database models for OSINT Investigation System
"""
from sqlalchemy import Column, String, Integer, Float, JSON, DateTime, Boolean, Text
from sqlalchemy.sql import func
from database.db import Base
import uuid
from datetime import datetime


class Investigation(Base):
    """Investigation model"""
    __tablename__ = "investigations"
    
    investigation_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, index=True, default="demo_user")
    target_type = Column(String)  # person, domain, email, username
    target_value = Column(String)
    status = Column(String, default="started")  # started, in_progress, completed, failed
    focus_areas = Column(JSON)  # List of focus areas
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    agent_states = Column(JSON, default=dict)  # Status of each agent


class EvidenceItem(Base):
    """Evidence item model"""
    __tablename__ = "evidence_items"
    
    evidence_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    investigation_id = Column(String, index=True)
    type = Column(String)  # social_profile, domain, email, news_article, etc.
    content = Column(JSON)  # Title, description, raw_data
    sources = Column(JSON)  # Array of source objects
    system_confidence = Column(String)  # high, medium, low
    confidence_score = Column(Float, default=0.0)
    user_confidence = Column(String, nullable=True)  # high, medium, low
    user_verified = Column(Boolean, nullable=True)
    user_notes = Column(Text, nullable=True)
    correlation_count = Column(Integer, default=0)
    correlated_evidence_ids = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    feedback_history = Column(JSON, default=list)


class UserFeedback(Base):
    """User feedback model"""
    __tablename__ = "user_feedback"
    
    feedback_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    investigation_id = Column(String, index=True)
    evidence_id = Column(String, index=True)
    user_id = Column(String, default="demo_user")
    user_confidence = Column(String)  # high, medium, low
    user_verified = Column(Boolean)
    user_notes = Column(Text, nullable=True)
    trigger_research = Column(Boolean, default=False)
    research_task_id = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
