"""
Collection Agent - Gathers data from multiple OSINT sources
"""
import asyncio
from typing import Dict, List
from datetime import datetime
import uuid
from sqlalchemy.orm import Session

from database.models import EvidenceItem
from services.data_sources import RedditSource, TwitterSource, NewsSource, WHOISSource
from utils.mock_data import generate_mock_evidence
from utils.logger import get_logger

logger = get_logger("collection_agent")


class CollectionAgent:
    """Agent responsible for collecting data from various OSINT sources"""
    
    def __init__(self):
        self.sources = {
            'reddit': RedditSource(),
            'twitter': TwitterSource(),
            'news': NewsSource(),
            'whois': WHOISSource()
        }
    
    async def run(
        self,
        investigation_id: str,
        target: dict,
        focus_areas: List[str],
        db: Session
    ) -> Dict:
        """Run collection agent"""
        target_type = target.get("type")
        target_value = target.get("value")
        
        logger.info(f"[{investigation_id}] Collection Agent: Starting collection for {target_type}={target_value}, focus_areas={focus_areas}")
        
        evidence_items = []
        evidence_ids = []
        
        # Collect from multiple sources in parallel
        tasks = []
        
        if "social_media" in focus_areas:
            tasks.append(self._collect_reddit(investigation_id, target_value, db))
            tasks.append(self._collect_twitter(investigation_id, target_value, db))
        
        if "news" in focus_areas:
            tasks.append(self._collect_news(investigation_id, target_value, db))
        
        if "public_records" in focus_areas and target_type in ["domain", "email"]:
            tasks.append(self._collect_whois(investigation_id, target_value, db))
        
        # Run all collection tasks in parallel
        logger.info(f"[{investigation_id}] Collection Agent: Running {len(tasks)} collection tasks in parallel")
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Flatten results
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"[{investigation_id}] Collection Agent: Task {i} failed: {result}")
            elif isinstance(result, list):
                evidence_items.extend(result)
                logger.info(f"[{investigation_id}] Collection Agent: Task {i} returned {len(result)} items")
            elif isinstance(result, dict) and 'evidence_items' in result:
                evidence_items.extend(result['evidence_items'])
                logger.info(f"[{investigation_id}] Collection Agent: Task {i} returned {len(result['evidence_items'])} items")
        
        # Extract evidence IDs
        evidence_ids = [item['evidence_id'] for item in evidence_items]
        
        logger.info(f"[{investigation_id}] Collection Agent: Total {len(evidence_items)} evidence items collected")
        
        return {
            'evidence_count': len(evidence_items),
            'evidence_ids': evidence_ids,
            'evidence_items': evidence_items
        }
    
    async def _collect_reddit(
        self,
        investigation_id: str,
        target_value: str,
        db: Session
    ) -> List[Dict]:
        """Collect from Reddit"""
        try:
            # Try real Reddit API
            items = await self.sources['reddit'].search(target_value)
            if items:
                return self._save_evidence_items(investigation_id, items, db)
        except Exception as e:
            logger.warning(f"Reddit collection error, using mock data: {e}")
        
        # Fallback to mock data
        return self._save_evidence_items(
            investigation_id,
            generate_mock_evidence(investigation_id, "reddit", 5),
            db
        )
    
    async def _collect_twitter(
        self,
        investigation_id: str,
        target_value: str,
        db: Session
    ) -> List[Dict]:
        """Collect from Twitter/X"""
        try:
            # Try real Twitter API
            items = await self.sources['twitter'].search(target_value)
            if items:
                return self._save_evidence_items(investigation_id, items, db)
        except Exception as e:
            logger.warning(f"Twitter collection error, using mock data: {e}")
        
        # Fallback to mock data
        return self._save_evidence_items(
            investigation_id,
            generate_mock_evidence(investigation_id, "twitter", 5),
            db
        )
    
    async def _collect_news(
        self,
        investigation_id: str,
        target_value: str,
        db: Session
    ) -> List[Dict]:
        """Collect from news sources"""
        try:
            # Try real NewsAPI
            items = await self.sources['news'].search(target_value)
            if items:
                return self._save_evidence_items(investigation_id, items, db)
        except Exception as e:
            logger.warning(f"News collection error, using mock data: {e}")
        
        # Fallback to mock data
        return self._save_evidence_items(
            investigation_id,
            generate_mock_evidence(investigation_id, "news", 4),
            db
        )
    
    async def _collect_whois(
        self,
        investigation_id: str,
        target_value: str,
        db: Session
    ) -> List[Dict]:
        """Collect WHOIS data"""
        try:
            items = await self.sources['whois'].lookup(target_value)
            if items:
                return self._save_evidence_items(investigation_id, items, db)
        except Exception as e:
            logger.warning(f"WHOIS collection error: {e}")
        
        return []
    
    def _save_evidence_items(
        self,
        investigation_id: str,
        items: List[Dict],
        db: Session
    ) -> List[Dict]:
        """Save evidence items to database"""
        saved_items = []
        for item_data in items:
            evidence_item = EvidenceItem(
                investigation_id=investigation_id,
                type=item_data.get('type', 'unknown'),
                content=item_data.get('content', {}),
                sources=item_data.get('sources', []),
                system_confidence=item_data.get('system_confidence', 'medium'),
                confidence_score=item_data.get('confidence_score', 0.5)
            )
            db.add(evidence_item)
            saved_items.append({
                'evidence_id': evidence_item.evidence_id,
                'type': evidence_item.type,
                'content': evidence_item.content,
                'sources': evidence_item.sources
            })
        
        db.commit()
        return saved_items
    
    async def verify_evidence(
        self,
        investigation_id: str,
        evidence_item: EvidenceItem,
        db: Session
    ):
        """Verify evidence by searching additional sources"""
        target_value = evidence_item.content.get('title', '') or evidence_item.content.get('description', '')
        
        # Search additional sources
        verification_items = []
        
        # Try different sources
        for source_name, source in self.sources.items():
            try:
                items = await source.search(target_value)
                if items:
                    verification_items.extend(items)
            except Exception as e:
                logger.debug(f"Verification from {source_name} failed: {e}")
        
        # Save verification evidence
        if verification_items:
            self._save_evidence_items(investigation_id, verification_items, db)
    
    async def find_corroborating_sources(
        self,
        investigation_id: str,
        evidence_item: EvidenceItem,
        db: Session
    ):
        """Find additional sources that corroborate evidence"""
        await self.verify_evidence(investigation_id, evidence_item, db)
