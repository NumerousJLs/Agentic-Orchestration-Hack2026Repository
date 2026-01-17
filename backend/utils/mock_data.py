"""
Mock data generator for demo purposes
"""
import uuid
from datetime import datetime, timedelta
from typing import List, Dict


def generate_mock_evidence(
    investigation_id: str,
    source_type: str,
    count: int = 5
) -> List[Dict]:
    """Generate mock evidence items for demo"""
    evidence_items = []
    
    mock_templates = {
        "reddit": {
            "type": "reddit_post",
            "titles": [
                "Active user in technology subreddits",
                "Participated in discussion about AI",
                "Posted about software development"
            ],
            "descriptions": [
                "User has been active in r/programming and r/technology for the past 2 years",
                "Engaged in discussions about artificial intelligence and machine learning",
                "Shared projects and code snippets related to web development"
            ],
            "reliability": 0.7
        },
        "twitter": {
            "type": "twitter_post",
            "titles": [
                "Twitter profile found",
                "Recent tweets about technology",
                "Active on social media"
            ],
            "descriptions": [
                "Twitter account with 500+ followers, active since 2020",
                "Recent tweets focus on technology and software development",
                "Engages with tech community and shares industry insights"
            ],
            "reliability": 0.8
        },
        "news": {
            "type": "news_article",
            "titles": [
                "Mentioned in tech news article",
                "Featured in industry publication",
                "Quoted in technology blog"
            ],
            "descriptions": [
                "Mentioned in article about emerging technologies",
                "Featured in industry publication discussing software trends",
                "Quoted in technology blog about AI development"
            ],
            "reliability": 0.8
        },
        "linkedin": {
            "type": "linkedin_profile",
            "titles": [
                "LinkedIn profile found",
                "Professional network profile",
                "Career information available"
            ],
            "descriptions": [
                "LinkedIn profile shows software engineer at tech company",
                "Professional network with 1000+ connections",
                "Career history includes positions at major tech companies"
            ],
            "reliability": 0.9
        }
    }
    
    template = mock_templates.get(source_type, mock_templates["reddit"])
    
    for i in range(count):
        title_idx = i % len(template["titles"])
        desc_idx = i % len(template["descriptions"])
        
        # Vary confidence scores
        confidence_scores = [0.9, 0.7, 0.5, 0.6, 0.8]
        confidence_score = confidence_scores[i % len(confidence_scores)]
        
        if confidence_score >= 0.7:
            confidence_level = "high"
        elif confidence_score >= 0.4:
            confidence_level = "medium"
        else:
            confidence_level = "low"
        
        # Vary timestamps
        days_ago = [1, 5, 15, 30, 60]
        timestamp = (datetime.utcnow() - timedelta(days=days_ago[i % len(days_ago)])).isoformat() + "Z"
        
        item = {
            "evidence_id": str(uuid.uuid4()),
            "type": template["type"],
            "content": {
                "title": template["titles"][title_idx],
                "description": template["descriptions"][desc_idx],
                "metadata": {
                    "source_type": source_type,
                    "generated": True
                }
            },
            "sources": [{
                "source_name": f"{source_type.title()} Mock Source",
                "source_type": "mock",
                "url": f"https://example.com/{source_type}/{i}",
                "timestamp": timestamp,
                "reliability_score": template["reliability"]
            }],
            "system_confidence": confidence_level,
            "confidence_score": confidence_score
        }
        
        evidence_items.append(item)
    
    return evidence_items
