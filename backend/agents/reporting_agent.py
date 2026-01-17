"""
Reporting Agent - Generates comprehensive investigation reports
"""
from typing import Dict, List
from datetime import datetime
import uuid

from database.models import Investigation, EvidenceItem
from services.anthropic_client import AnthropicClient
from utils.logger import get_logger

logger = get_logger(__name__)


class ReportingAgent:
    """Agent responsible for generating investigation reports"""
    
    def __init__(self):
        self.anthropic = AnthropicClient()
    
    async def generate_report(
        self,
        investigation: Investigation,
        evidence_items: List[EvidenceItem]
    ) -> Dict:
        """Generate comprehensive investigation report"""
        # Separate by confidence
        high_confidence = [item for item in evidence_items if item.system_confidence == "high"]
        medium_confidence = [item for item in evidence_items if item.system_confidence == "medium"]
        low_confidence = [item for item in evidence_items if item.system_confidence == "low"]
        
        user_verified = [item for item in evidence_items if item.user_verified is True]
        
        # Generate summary using Claude
        summary = await self._generate_summary(investigation, evidence_items)
        
        # Generate key findings
        key_findings = await self._generate_key_findings(evidence_items)
        
        # Create report structure
        report = {
            "report_id": str(uuid.uuid4()),
            "investigation_id": investigation.investigation_id,
            "summary": summary,
            "key_findings": key_findings,
            "confidence_distribution": {
                "high": len(high_confidence),
                "medium": len(medium_confidence),
                "low": len(low_confidence),
                "user_verified": len(user_verified)
            },
            "sections": {
                "executive_summary": summary,
                "high_confidence_items": self._format_evidence_items(high_confidence),
                "medium_confidence_items": self._format_evidence_items(medium_confidence),
                "low_confidence_items": self._format_evidence_items(low_confidence),
                "user_verified_items": self._format_evidence_items(user_verified)
            },
            "generated_at": datetime.utcnow().isoformat() + "Z"
        }
        
        return report
    
    async def _generate_summary(
        self,
        investigation: Investigation,
        evidence_items: List[EvidenceItem]
    ) -> str:
        """Generate executive summary using Claude"""
        evidence_count = len(evidence_items)
        high_count = sum(1 for item in evidence_items if item.system_confidence == "high")
        user_verified_count = sum(1 for item in evidence_items if item.user_verified is True)
        
        try:
            response = await self.anthropic.generate_summary(
                investigation.target_type,
                investigation.target_value,
                evidence_count,
                high_count,
                user_verified_count
            )
            return response.get('summary', 'Investigation completed successfully.')
        except Exception as e:
            logger.error(f"Summary generation error: {e}", exc_info=True)
            return f"Investigation of {investigation.target_type} '{investigation.target_value}' found {evidence_count} evidence items, with {high_count} high-confidence findings."
    
    async def _generate_key_findings(self, evidence_items: List[EvidenceItem]) -> List[str]:
        """Generate key findings using Claude"""
        # Get top evidence items
        top_items = sorted(
            evidence_items,
            key=lambda x: x.confidence_score,
            reverse=True
        )[:5]
        
        findings_text = []
        for item in top_items:
            title = item.content.get('title', '') if item.content else ''
            findings_text.append(f"- {title}")
        
        try:
            response = await self.anthropic.generate_findings(findings_text)
            return response.get('findings', findings_text)
        except Exception as e:
            logger.error(f"Findings generation error: {e}", exc_info=True)
            return findings_text
    
    def _format_evidence_items(self, items: List[EvidenceItem]) -> List[Dict]:
        """Format evidence items for report"""
        formatted = []
        for item in items:
            formatted.append({
                "evidence_id": item.evidence_id,
                "type": item.type,
                "title": item.content.get('title', '') if item.content else '',
                "description": item.content.get('description', '') if item.content else '',
                "sources": item.sources or [],
                "confidence": item.system_confidence,
                "user_verified": item.user_verified
            })
        return formatted
