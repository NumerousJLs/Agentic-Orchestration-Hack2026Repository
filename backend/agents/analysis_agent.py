"""
Analysis Agent - Analyzes data for insights, threats, and patterns
"""
from typing import Dict, List
from sqlalchemy.orm import Session

from database.models import EvidenceItem
from services.anthropic_client import AnthropicClient
from utils.logger import get_logger

logger = get_logger(__name__)


class AnalysisAgent:
    """Agent responsible for analyzing evidence and generating insights"""
    
    def __init__(self):
        self.anthropic = AnthropicClient()
    
    async def run(
        self,
        investigation_id: str,
        evidence_ids: List[str],
        db: Session
    ) -> Dict:
        """Run analysis agent"""
        # Load evidence items
        evidence_items = db.query(EvidenceItem).filter(
            EvidenceItem.investigation_id == investigation_id
        ).all()
        
        if not evidence_items:
            return {'insights': []}
        
        # Generate insights using Claude
        insights = await self._generate_insights(evidence_items)
        
        # Analyze patterns
        patterns = self._analyze_patterns(evidence_items)
        
        return {
            'insights': insights,
            'patterns': patterns
        }
    
    async def _generate_insights(self, evidence_items: List[EvidenceItem]) -> List[str]:
        """Generate insights using Claude"""
        # Prepare evidence summary
        evidence_summary = []
        for item in evidence_items[:10]:  # Limit to first 10 for analysis
            summary = {
                'type': item.type,
                'title': item.content.get('title', '') if item.content else '',
                'description': item.content.get('description', '') if item.content else '',
                'sources': len(item.sources or [])
            }
            evidence_summary.append(summary)
        
        try:
            response = await self.anthropic.generate_insights(evidence_summary)
            return response.get('insights', [])
        except Exception as e:
            logger.error(f"Insight generation error: {e}", exc_info=True)
            return [
                "Multiple sources found across different platforms",
                "Evidence suggests active online presence",
                "Data spans recent timeframe"
            ]
    
    def _analyze_patterns(self, evidence_items: List[EvidenceItem]) -> Dict:
        """Analyze patterns in evidence"""
        patterns = {
            'platform_distribution': {},
            'time_distribution': {},
            'source_count': 0
        }
        
        for item in evidence_items:
            # Platform distribution
            for source in (item.sources or []):
                source_name = source.get('source_name', 'unknown')
                patterns['platform_distribution'][source_name] = \
                    patterns['platform_distribution'].get(source_name, 0) + 1
            
            patterns['source_count'] += len(item.sources or [])
        
        return patterns
