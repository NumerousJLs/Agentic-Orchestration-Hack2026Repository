"""
Report API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from database.db import get_db
from database.models import Investigation, EvidenceItem
from agents.reporting_agent import ReportingAgent

router = APIRouter()
reporting_agent = ReportingAgent()


@router.get("/{investigation_id}/report")
async def get_report(
    investigation_id: str,
    db: Session = Depends(get_db)
):
    """Get investigation report"""
    investigation = db.query(Investigation).filter(
        Investigation.investigation_id == investigation_id
    ).first()
    
    if not investigation:
        raise HTTPException(status_code=404, detail="Investigation not found")
    
    # Get all evidence items
    evidence_items = db.query(EvidenceItem).filter(
        EvidenceItem.investigation_id == investigation_id
    ).all()
    
    # Generate report
    report = await reporting_agent.generate_report(
        investigation,
        evidence_items
    )
    
    return report
