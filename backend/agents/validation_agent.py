"""
Validation Agent - Verifies data quality and assigns confidence scores
"""
from typing import Dict, List
from sqlalchemy.orm import Session

from database.models import EvidenceItem
from utils.confidence_calculator import calculate_system_confidence


class ValidationAgent:
    """Agent responsible for validating evidence and calculating confidence"""
    
    async def run(
        self,
        investigation_id: str,
        db: Session
    ) -> Dict:
        """Run validation agent"""
        # Load all evidence items
        evidence_items = db.query(EvidenceItem).filter(
            EvidenceItem.investigation_id == investigation_id
        ).all()
        
        validated_count = 0
        
        for item in evidence_items:
            # Calculate confidence score
            confidence_level, confidence_score = calculate_system_confidence(item)
            
            # Update evidence item
            item.system_confidence = confidence_level
            item.confidence_score = confidence_score
            db.commit()
            
            validated_count += 1
        
        return {
            'validated_count': validated_count,
            'high_confidence': sum(1 for item in evidence_items if item.system_confidence == "high"),
            'medium_confidence': sum(1 for item in evidence_items if item.system_confidence == "medium"),
            'low_confidence': sum(1 for item in evidence_items if item.system_confidence == "low")
        }
