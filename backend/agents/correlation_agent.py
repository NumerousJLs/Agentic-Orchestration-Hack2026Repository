"""
Correlation Agent - Finds connections and relationships between data points
"""
import asyncio
from typing import Dict, List
from sqlalchemy.orm import Session

from database.models import EvidenceItem
from services.anthropic_client import AnthropicClient
from services.vector_db import VectorDB
from utils.logger import get_logger

logger = get_logger(__name__)


class CorrelationAgent:
    """Agent responsible for correlating evidence and finding relationships"""
    
    def __init__(self):
        self.anthropic = AnthropicClient()
        self.vector_db = VectorDB()
    
    async def run(
        self,
        investigation_id: str,
        evidence_ids: List[str],
        db: Session
    ) -> Dict:
        """Run correlation agent"""
        # Load evidence items
        evidence_items = db.query(EvidenceItem).filter(
            EvidenceItem.investigation_id == investigation_id
        ).all()
        
        if not evidence_items:
            return {'correlations': []}
        
        # Extract entities from all evidence using Claude
        all_entities = []
        for item in evidence_items:
            entities = await self._extract_entities(item)
            all_entities.extend(entities)
        
        # Find correlations
        correlations = await self._find_correlations(evidence_items, all_entities)
        
        # Update evidence items with correlation data
        for item in evidence_items:
            correlated_ids = [
                corr['evidence_id'] for corr in correlations
                if corr['evidence_id_1'] == item.evidence_id or corr['evidence_id_2'] == item.evidence_id
            ]
            
            item.correlation_count = len(correlated_ids)
            item.correlated_evidence_ids = correlated_ids
            db.commit()
        
        return {'correlations': correlations}
    
    async def _extract_entities(self, evidence_item: EvidenceItem) -> List[Dict]:
        """Extract entities from evidence using Claude"""
        content_text = ""
        if evidence_item.content:
            content_text = evidence_item.content.get('title', '') + " " + evidence_item.content.get('description', '')
        
        if not content_text:
            return []
        
        try:
            response = await self.anthropic.extract_entities(content_text)
            return response.get('entities', [])
        except Exception as e:
            logger.error(f"Entity extraction error for evidence {evidence_item.evidence_id}: {e}", exc_info=True)
            return []
    
    async def _find_correlations(
        self,
        evidence_items: List[EvidenceItem],
        entities: List[Dict]
    ) -> List[Dict]:
        """Find correlations between evidence items"""
        correlations = []
        
        # Group entities by type and value
        entity_map = {}
        for entity in entities:
            entity_type = entity.get('type')
            entity_value = entity.get('value', '').lower()
            if entity_type and entity_value:
                if entity_value not in entity_map:
                    entity_map[entity_value] = []
                entity_map[entity_value].append(entity)
        
        # Find evidence items that share entities
        for i, item1 in enumerate(evidence_items):
            for j, item2 in enumerate(evidence_items[i+1:], start=i+1):
                # Check if they share entities
                shared_entities = self._find_shared_entities(item1, item2, entity_map)
                
                if shared_entities:
                    correlations.append({
                        'evidence_id_1': item1.evidence_id,
                        'evidence_id_2': item2.evidence_id,
                        'shared_entities': shared_entities,
                        'correlation_strength': len(shared_entities)
                    })
        
        return correlations
    
    def _find_shared_entities(
        self,
        item1: EvidenceItem,
        item2: EvidenceItem,
        entity_map: Dict
    ) -> List[Dict]:
        """Find entities shared between two evidence items"""
        # Simple text-based correlation
        text1 = ""
        if item1.content:
            text1 = (item1.content.get('title', '') + " " + item1.content.get('description', '')).lower()
        
        text2 = ""
        if item2.content:
            text2 = (item2.content.get('title', '') + " " + item2.content.get('description', '')).lower()
        
        shared = []
        for entity_value, entity_list in entity_map.items():
            if entity_value in text1 and entity_value in text2:
                shared.extend(entity_list)
        
        return shared
