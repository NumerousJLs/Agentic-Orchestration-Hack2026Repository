"""
Evidence API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from pydantic import BaseModel

from database.db import get_db
from database.models import EvidenceItem

router = APIRouter()


class EvidenceItemResponse(BaseModel):
    evidence_id: str
    type: str
    content: dict
    sources: List[dict]
    system_confidence: str
    confidence_score: float
    user_confidence: Optional[str]
    user_verified: Optional[bool]
    correlation_count: int
    created_at: str
    updated_at: str


@router.get("/{investigation_id}/evidence")
async def get_evidence(
    investigation_id: str,
    confidence: Optional[str] = Query(None, description="Filter by confidence: high, medium, low"),
    verified: Optional[bool] = Query(None, description="Filter by verified status"),
    db: Session = Depends(get_db)
):
    """Get evidence items for an investigation"""
    query = db.query(EvidenceItem).filter(
        EvidenceItem.investigation_id == investigation_id
    )
    
    # Apply filters
    if confidence:
        query = query.filter(EvidenceItem.system_confidence == confidence)
    
    if verified is not None:
        query = query.filter(EvidenceItem.user_verified == verified)
    
    evidence_items = query.order_by(EvidenceItem.created_at.desc()).all()
    
    # Count by confidence
    high_count = sum(1 for item in evidence_items if item.system_confidence == "high")
    medium_count = sum(1 for item in evidence_items if item.system_confidence == "medium")
    low_count = sum(1 for item in evidence_items if item.system_confidence == "low")
    
    # Convert to response format
    evidence_list = []
    for item in evidence_items:
        evidence_list.append({
            "evidence_id": item.evidence_id,
            "type": item.type,
            "content": item.content or {},
            "sources": item.sources or [],
            "system_confidence": item.system_confidence,
            "confidence_score": item.confidence_score,
            "user_confidence": item.user_confidence,
            "user_verified": item.user_verified,
            "correlation_count": item.correlation_count,
            "correlated_evidence_ids": item.correlated_evidence_ids or [],
            "created_at": item.created_at.isoformat() if item.created_at else None,
            "updated_at": item.updated_at.isoformat() if item.updated_at else None
        })
    
    return {
        "evidence_items": evidence_list,
        "total_count": len(evidence_list),
        "high_confidence_count": high_count,
        "medium_confidence_count": medium_count,
        "low_confidence_count": low_count
    }
