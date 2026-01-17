"""
Confidence calculation logic for evidence items
"""
from datetime import datetime, timezone
from database.models import EvidenceItem


def calculate_system_confidence(evidence_item: EvidenceItem) -> tuple[str, float]:
    """
    Calculate system confidence level and score
    
    Returns:
        tuple: (confidence_level, confidence_score)
        confidence_level: "high", "medium", or "low"
        confidence_score: float between 0.0 and 1.0
    """
    factors = {
        "source_count": len(evidence_item.sources or []),
        "source_reliability": _calculate_source_reliability(evidence_item.sources or []),
        "correlation_count": evidence_item.correlation_count or 0,
        "data_freshness": _calculate_freshness(evidence_item.created_at),
        "source_diversity": _calculate_diversity(evidence_item.sources or [])
    }
    
    # Weighted score calculation
    score = (
        min(factors["source_count"] / 5.0, 1.0) * 0.2 +  # Up to 5 sources = full points
        factors["source_reliability"] * 0.3 +
        min(factors["correlation_count"] / 5.0, 1.0) * 0.2 +  # Up to 5 correlations = full points
        factors["data_freshness"] * 0.15 +
        factors["source_diversity"] * 0.15
    )
    
    # Map to confidence level
    if score >= 0.7:
        return "high", score
    elif score >= 0.4:
        return "medium", score
    else:
        return "low", score


def _calculate_source_reliability(sources: list) -> float:
    """Calculate average reliability score of sources"""
    if not sources:
        return 0.0
    
    reliability_scores = [
        source.get("reliability_score", 0.5)
        for source in sources
        if isinstance(source, dict)
    ]
    
    if not reliability_scores:
        return 0.5  # Default
    
    return sum(reliability_scores) / len(reliability_scores)


def _calculate_freshness(created_at: datetime) -> float:
    """Calculate data freshness score (0.0 to 1.0)"""
    if not created_at:
        return 0.5  # Default
    
    now = datetime.now(timezone.utc)
    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)
    
    age_days = (now - created_at).days
    
    # Freshness scoring:
    # 0 days = 1.0
    # 30 days = 0.8
    # 90 days = 0.5
    # 365 days = 0.2
    # 730+ days = 0.1
    
    if age_days <= 0:
        return 1.0
    elif age_days <= 30:
        return 1.0 - (age_days / 30.0) * 0.2
    elif age_days <= 90:
        return 0.8 - ((age_days - 30) / 60.0) * 0.3
    elif age_days <= 365:
        return 0.5 - ((age_days - 90) / 275.0) * 0.3
    else:
        return max(0.1, 0.2 - ((age_days - 365) / 365.0) * 0.1)


def _calculate_diversity(sources: list) -> float:
    """Calculate source diversity score"""
    if not sources:
        return 0.0
    
    if len(sources) == 1:
        return 0.3  # Single source = low diversity
    
    # Count unique source types/names
    source_names = set()
    for source in sources:
        if isinstance(source, dict):
            source_name = source.get("source_name", "unknown")
            source_names.add(source_name)
    
    # Diversity score based on number of unique sources
    unique_count = len(source_names)
    if unique_count >= 3:
        return 1.0
    elif unique_count == 2:
        return 0.7
    else:
        return 0.4
