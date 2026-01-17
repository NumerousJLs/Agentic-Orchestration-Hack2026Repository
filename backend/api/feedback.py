"""
User feedback API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
import uuid
from datetime import datetime

from database.db import get_db
from database.models import EvidenceItem, UserFeedback
from services.orchestrator import LocalOrchestrator

router = APIRouter()
orchestrator = LocalOrchestrator()


class FeedbackCreate(BaseModel):
    user_confidence: str  # high, medium, low
    user_verified: bool
    user_notes: Optional[str] = None
    trigger_research: bool = False


class FeedbackResponse(BaseModel):
    feedback_id: str
    status: str
    research_triggered: bool
    message: str


@router.post("/{investigation_id}/evidence/{evidence_id}/feedback", response_model=FeedbackResponse)
async def submit_feedback(
    investigation_id: str,
    evidence_id: str,
    feedback: FeedbackCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    user_id: str = "demo_user"
):
    """Submit user feedback for an evidence item"""
    # Verify evidence exists
    evidence_item = db.query(EvidenceItem).filter(
        EvidenceItem.evidence_id == evidence_id,
        EvidenceItem.investigation_id == investigation_id
    ).first()
    
    if not evidence_item:
        raise HTTPException(status_code=404, detail="Evidence item not found")
    
    # Create feedback record
    feedback_id = str(uuid.uuid4())
    db_feedback = UserFeedback(
        feedback_id=feedback_id,
        investigation_id=investigation_id,
        evidence_id=evidence_id,
        user_id=user_id,
        user_confidence=feedback.user_confidence,
        user_verified=feedback.user_verified,
        user_notes=feedback.user_notes,
        trigger_research=feedback.trigger_research
    )
    
    db.add(db_feedback)
    
    # Update evidence item
    evidence_item.user_confidence = feedback.user_confidence
    evidence_item.user_verified = feedback.user_verified
    if feedback.user_notes:
        evidence_item.user_notes = feedback.user_notes
    
    # Update feedback history
    if not evidence_item.feedback_history:
        evidence_item.feedback_history = []
    
    evidence_item.feedback_history.append({
        "user_id": user_id,
        "user_confidence": feedback.user_confidence,
        "user_verified": feedback.user_verified,
        "timestamp": datetime.utcnow().isoformat()
    })
    
    evidence_item.updated_at = datetime.utcnow()
    
    db.commit()
    
    # Trigger research if requested
    research_triggered = False
    if feedback.trigger_research:
        research_task_id = str(uuid.uuid4())
        db_feedback.research_task_id = research_task_id
        
        # Start research in background
        background_tasks.add_task(
            orchestrator.trigger_research,
            investigation_id,
            evidence_id,
            feedback.user_confidence,
            feedback.user_notes
        )
        
        research_triggered = True
        db.commit()
    
    message = "Feedback recorded."
    if research_triggered:
        message += " Research agent triggered."
    
    return FeedbackResponse(
        feedback_id=feedback_id,
        status="recorded",
        research_triggered=research_triggered,
        message=message
    )


@router.post("/{investigation_id}/research")
async def trigger_research(
    investigation_id: str,
    evidence_ids: list,
    research_focus: str = "verify",  # verify, expand, corroborate
    priority: str = "high",
    background_tasks: BackgroundTasks = None,
    db: Session = Depends(get_db)
):
    """Manually trigger research for evidence items"""
    research_task_id = str(uuid.uuid4())
    
    if background_tasks:
        for evidence_id in evidence_ids:
            background_tasks.add_task(
                orchestrator.trigger_research,
                investigation_id,
                evidence_id,
                research_focus=research_focus,
                priority=priority
            )
    
    return {
        "research_task_id": research_task_id,
        "status": "queued",
        "estimated_completion": datetime.utcnow().replace(microsecond=0).isoformat() + "Z"
    }
