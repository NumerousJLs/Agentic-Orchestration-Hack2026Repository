"""
Anthropic Claude API client
"""
import os
from typing import Dict, List, Any
from anthropic import Anthropic
import json


class AnthropicClient:
    """Client for Anthropic Claude API"""
    
    def __init__(self):
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            print("⚠️  WARNING: ANTHROPIC_API_KEY not found. Using mock responses.")
            self.client = None
            self.model = "claude-3-5-sonnet-20241022"
        else:
            self.client = Anthropic(api_key=api_key)
            self.model = "claude-3-5-sonnet-20241022"
    
    async def extract_entities(self, text: str) -> Dict[str, List[Dict]]:
        """Extract entities from text"""
        if not self.client:
            # Return mock entities
            return {"entities": []}
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                messages=[{
                    "role": "user",
                    "content": f"""Extract entities (people, organizations, locations, dates, emails, usernames) from this text:

{text}

Return as JSON with this structure:
{{
  "entities": [
    {{"type": "person", "value": "...", "confidence": 0.9}},
    {{"type": "organization", "value": "...", "confidence": 0.8}}
  ]
}}

Only return valid JSON."""
                }]
            )
            
            content = response.content[0].text
            # Extract JSON from response
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            result = json.loads(content)
            return result
        except Exception as e:
            print(f"Entity extraction error: {e}")
            return {"entities": []}
    
    async def generate_insights(self, evidence_summary: List[Dict]) -> Dict[str, List[str]]:
        """Generate insights from evidence"""
        if not self.client:
            return {"insights": ["Multiple sources found", "Evidence suggests active presence"]}
        
        try:
            evidence_text = json.dumps(evidence_summary, indent=2)
            
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                messages=[{
                    "role": "user",
                    "content": f"""Analyze this OSINT evidence and provide 3-5 key insights:

{evidence_text}

Return as JSON:
{{
  "insights": [
    "Insight 1",
    "Insight 2"
  ]
}}

Only return valid JSON."""
                }]
            )
            
            content = response.content[0].text
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            result = json.loads(content)
            return result
        except Exception as e:
            print(f"Insight generation error: {e}")
            return {"insights": ["Multiple sources found", "Evidence suggests active presence"]}
    
    async def generate_summary(
        self,
        target_type: str,
        target_value: str,
        evidence_count: int,
        high_count: int,
        user_verified_count: int
    ) -> Dict[str, str]:
        """Generate executive summary"""
        if not self.client:
            return {
                "summary": f"Investigation of {target_type} '{target_value}' found {evidence_count} evidence items, with {high_count} high-confidence findings."
            }
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=512,
                messages=[{
                    "role": "user",
                    "content": f"""Generate a 2-3 paragraph executive summary for an OSINT investigation:

Target: {target_type} - {target_value}
Total Evidence Items: {evidence_count}
High Confidence Items: {high_count}
User Verified Items: {user_verified_count}

Write a professional summary suitable for an investigation report.

Return as JSON:
{{
  "summary": "Summary text here..."
}}

Only return valid JSON."""
                }]
            )
            
            content = response.content[0].text
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            result = json.loads(content)
            return result
        except Exception as e:
            print(f"Summary generation error: {e}")
            return {
                "summary": f"Investigation of {target_type} '{target_value}' found {evidence_count} evidence items, with {high_count} high-confidence findings."
            }
    
    async def generate_findings(self, findings_text: List[str]) -> Dict[str, List[str]]:
        """Generate key findings"""
        if not self.client:
            return {"findings": findings_text}
        
        try:
            findings_str = "\n".join(findings_text)
            
            response = self.client.messages.create(
                model=self.model,
                max_tokens=512,
                messages=[{
                    "role": "user",
                    "content": f"""Summarize these evidence items into 3-5 key findings:

{findings_str}

Return as JSON:
{{
  "findings": [
    "Finding 1",
    "Finding 2"
  ]
}}

Only return valid JSON."""
                }]
            )
            
            content = response.content[0].text
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            result = json.loads(content)
            return result
        except Exception as e:
            print(f"Findings generation error: {e}")
            return {"findings": findings_text}
