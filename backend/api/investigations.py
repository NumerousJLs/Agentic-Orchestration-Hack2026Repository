"""
Investigation API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import uuid

from database.db import get_db
from database.models import Investigation
from services.orchestrator import LocalOrchestrator
from utils.logger import get_logger

router = APIRouter()
orchestrator = LocalOrchestrator()
logger = get_logger("investigations")


class InvestigationCreate(BaseModel):
    target: dict  # {"type": "person"|"domain"|"email"|"username", "value": "string"}
    focus_areas: List[str] = ["social_media", "public_records", "news"]
    user_id: str = "demo_user"


class InvestigationResponse(BaseModel):
    investigation_id: str
    status: str
    estimated_completion: Optional[str] = None


@router.post("", response_model=InvestigationResponse)
async def create_investigation(
    investigation: InvestigationCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Create a new investigation"""
    logger.info(f"Creating investigation: {investigation.target.get('type')} = {investigation.target.get('value')}")
    investigation_id = str(uuid.uuid4())
    
    # Create investigation record
    db_investigation = Investigation(
        investigation_id=investigation_id,
        user_id=investigation.user_id,
        target_type=investigation.target.get("type"),
        target_value=investigation.target.get("value"),
        status="started",
        focus_areas=investigation.focus_areas,
        agent_states={
            "collection_agent": "pending",
            "correlation_agent": "pending",
            "analysis_agent": "pending",
            "validation_agent": "pending",
            "reporting_agent": "pending"
        }
    )
    
    db.add(db_investigation)
    db.commit()
    db.refresh(db_investigation)
    
    # Start investigation in background
    try:
        background_tasks.add_task(
            orchestrator.start_investigation,
            investigation_id,
            investigation.target,
            investigation.focus_areas
        )
        logger.info(f"Investigation {investigation_id} started in background")
    except Exception as e:
        logger.error(f"Failed to start investigation {investigation_id}: {e}", exc_info=True)
        investigation.status = "failed"
        db.commit()
        raise HTTPException(status_code=500, detail=f"Failed to start investigation: {str(e)}")
    
    # Estimate completion (30-60 seconds)
    estimated_completion = datetime.utcnow().replace(microsecond=0).isoformat() + "Z"
    
    logger.info(f"Investigation {investigation_id} created successfully")
    return InvestigationResponse(
        investigation_id=investigation_id,
        status="started",
        estimated_completion=estimated_completion
    )


@router.get("/{investigation_id}")
async def get_investigation(
    investigation_id: str,
    db: Session = Depends(get_db)
):
    """Get investigation status"""
    investigation = db.query(Investigation).filter(
        Investigation.investigation_id == investigation_id
    ).first()
    
    if not investigation:
        raise HTTPException(status_code=404, detail="Investigation not found")
    
    # Calculate progress based on agent states
    agent_states = investigation.agent_states or {}
    completed_agents = sum(1 for state in agent_states.values() if state == "completed")
    total_agents = len(agent_states)
    progress_percentage = (completed_agents / total_agents) if total_agents > 0 else 0
    
    # Calculate individual agent progress
    progress = {
        "collection": 0.0,
        "correlation": 0.0,
        "analysis": 0.0,
        "validation": 0.0,
        "reporting": 0.0
    }
    
    if agent_states.get("collection_agent") == "completed":
        progress["collection"] = 1.0
    elif agent_states.get("collection_agent") == "running":
        progress["collection"] = 0.5
    
    if agent_states.get("correlation_agent") == "completed":
        progress["correlation"] = 1.0
    elif agent_states.get("correlation_agent") == "running":
        progress["correlation"] = 0.5
    
    if agent_states.get("analysis_agent") == "completed":
        progress["analysis"] = 1.0
    elif agent_states.get("analysis_agent") == "running":
        progress["analysis"] = 0.5
    
    if agent_states.get("validation_agent") == "completed":
        progress["validation"] = 1.0
    elif agent_states.get("validation_agent") == "running":
        progress["validation"] = 0.5
    
    if agent_states.get("reporting_agent") == "completed":
        progress["reporting"] = 1.0
    elif agent_states.get("reporting_agent") == "running":
        progress["reporting"] = 0.5
    
    return {
        "investigation_id": investigation.investigation_id,
        "status": investigation.status,
        "progress": progress,
        "agents_status": agent_states,
        "created_at": investigation.created_at.isoformat() if investigation.created_at else None,
        "updated_at": investigation.updated_at.isoformat() if investigation.updated_at else None
    }
