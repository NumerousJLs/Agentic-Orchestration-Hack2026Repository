"""
Local orchestrator for multi-agent coordination
"""
import asyncio
from typing import Dict, List
from datetime import datetime
from sqlalchemy.orm import Session

from agents.collection_agent import CollectionAgent
from agents.correlation_agent import CorrelationAgent
from agents.analysis_agent import AnalysisAgent
from agents.validation_agent import ValidationAgent
from agents.reporting_agent import ReportingAgent
from database.db import SessionLocal
from database.models import Investigation, EvidenceItem
from utils.logger import get_logger

logger = get_logger("orchestrator")


class LocalOrchestrator:
    """Orchestrates multi-agent OSINT investigation workflow"""
    
    def __init__(self):
        self.agents = {
            'collection': CollectionAgent(),
            'correlation': CorrelationAgent(),
            'analysis': AnalysisAgent(),
            'validation': ValidationAgent(),
            'reporting': ReportingAgent()
        }
    
    async def start_investigation(
        self,
        investigation_id: str,
        target: dict,
        focus_areas: List[str]
    ):
        """Start investigation workflow"""
        logger.info(f"[{investigation_id}] Starting investigation workflow for {target.get('type')}: {target.get('value')}")
        db = SessionLocal()
        try:
            # Update investigation status
            investigation = db.query(Investigation).filter(
                Investigation.investigation_id == investigation_id
            ).first()
            
            if not investigation:
                return
            
            investigation.status = "in_progress"
            if not investigation.agent_states:
                investigation.agent_states = {}
            investigation.agent_states["collection_agent"] = "running"
            db.commit()
            
            logger.info(f"[{investigation_id}] Phase 1: Starting Collection Agent")
            # Phase 1: Collection (5-20 seconds)
            collection_result = await self.agents['collection'].run(
                investigation_id,
                target,
                focus_areas,
                db
            )
            logger.info(f"[{investigation_id}] Phase 1: Collection Agent completed - {collection_result.get('evidence_count', 0)} items found")
            
            investigation.agent_states["collection_agent"] = "completed"
            investigation.agent_states["correlation_agent"] = "running"
            db.commit()
            
            # Phase 2: Correlation (20-35 seconds) - runs in parallel with analysis
            correlation_task = asyncio.create_task(
                self.agents['correlation'].run(
                    investigation_id,
                    collection_result.get('evidence_ids', []),
                    db
                )
            )
            
            # Phase 3: Analysis (20-35 seconds) - runs in parallel
            analysis_task = asyncio.create_task(
                self.agents['analysis'].run(
                    investigation_id,
                    collection_result.get('evidence_ids', []),
                    db
                )
            )
            
            # Wait for both to complete
            correlation_result, analysis_result = await asyncio.gather(
                correlation_task,
                analysis_task
            )
            
            investigation.agent_states["correlation_agent"] = "completed"
            investigation.agent_states["analysis_agent"] = "completed"
            investigation.agent_states["validation_agent"] = "running"
            db.commit()
            
            # Phase 4: Validation (35-45 seconds)
            validation_result = await self.agents['validation'].run(
                investigation_id,
                db
            )
            
            investigation.agent_states["validation_agent"] = "completed"
            investigation.status = "completed"
            investigation.completed_at = datetime.utcnow()
            db.commit()
            
        except Exception as e:
            # Update status to failed
            investigation = db.query(Investigation).filter(
                Investigation.investigation_id == investigation_id
            ).first()
            if investigation:
                investigation.status = "failed"
                db.commit()
            raise e
        finally:
            db.close()
    
    async def trigger_research(
        self,
        investigation_id: str,
        evidence_id: str,
        user_confidence: str = None,
        user_notes: str = None,
        research_focus: str = "verify",
        priority: str = "high"
    ):
        """Trigger research agent based on user feedback"""
        db = SessionLocal()
        try:
            # Get evidence item
            evidence_item = db.query(EvidenceItem).filter(
                EvidenceItem.evidence_id == evidence_id
            ).first()
            
            if not evidence_item:
                return
            
            # Determine research strategy based on feedback
            if user_confidence == "low" and research_focus == "verify":
                # Need verification - search additional sources
                await self.agents['collection'].verify_evidence(
                    investigation_id,
                    evidence_item,
                    db
                )
            elif user_confidence == "medium" and research_focus == "corroborate":
                # Need more sources
                await self.agents['collection'].find_corroborating_sources(
                    investigation_id,
                    evidence_item,
                    db
                )
            
            # Re-run correlation and analysis on new data
            evidence_ids = [evidence_id]
            await self.agents['correlation'].run(
                investigation_id,
                evidence_ids,
                db
            )
            
            await self.agents['analysis'].run(
                investigation_id,
                evidence_ids,
                db
            )
            
        finally:
            db.close()
