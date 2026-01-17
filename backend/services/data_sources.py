"""
Data source integrations for OSINT collection
"""
import os
import asyncio
from typing import List, Dict
import requests
import praw
import tweepy
try:
    import whois
except ImportError:
    try:
        import python_whois as whois
    except ImportError:
        whois = None
from dotenv import load_dotenv

load_dotenv()


class RedditSource:
    """Reddit API integration"""
    
    def __init__(self):
        self.client_id = os.getenv("REDDIT_CLIENT_ID")
        self.client_secret = os.getenv("REDDIT_CLIENT_SECRET")
        self.user_agent = os.getenv("REDDIT_USER_AGENT", "OSINTInvestigation/1.0")
        self.reddit = None
        
        if self.client_id and self.client_secret:
            try:
                self.reddit = praw.Reddit(
                    client_id=self.client_id,
                    client_secret=self.client_secret,
                    user_agent=self.user_agent
                )
            except Exception as e:
                print(f"Reddit initialization error: {e}")
    
    async def search(self, query: str, limit: int = 5) -> List[Dict]:
        """Search Reddit for query"""
        if not self.reddit:
            return []
        
        try:
            items = []
            for submission in self.reddit.subreddit("all").search(query, limit=limit):
                items.append({
                    "type": "reddit_post",
                    "content": {
                        "title": submission.title,
                        "description": submission.selftext[:500] if submission.selftext else "",
                        "author": str(submission.author),
                        "subreddit": str(submission.subreddit),
                        "score": submission.score,
                        "created_utc": submission.created_utc
                    },
                    "sources": [{
                        "source_name": "Reddit API",
                        "url": f"https://reddit.com{submission.permalink}",
                        "timestamp": str(submission.created_utc),
                        "reliability_score": 0.7
                    }],
                    "system_confidence": "medium",
                    "confidence_score": 0.6
                })
            return items
        except Exception as e:
            print(f"Reddit search error: {e}")
            return []


class TwitterSource:
    """Twitter/X API integration"""
    
    def __init__(self):
        self.api_key = os.getenv("TWITTER_API_KEY")
        self.api_secret = os.getenv("TWITTER_API_SECRET")
        self.bearer_token = os.getenv("TWITTER_BEARER_TOKEN")
        self.api = None
        
        if self.api_key and self.api_secret:
            try:
                self.api = tweepy.Client(
                    bearer_token=self.bearer_token,
                    consumer_key=self.api_key,
                    consumer_secret=self.api_secret,
                    wait_on_rate_limit=False  # Don't wait, return empty instead
                )
            except Exception as e:
                print(f"Twitter initialization error: {e}")
    
    async def search(self, query: str, limit: int = 5) -> List[Dict]:
        """Search Twitter for query"""
        if not self.api:
            return []
        
        try:
            tweets = self.api.search_recent_tweets(
                query=query,
                max_results=min(limit, 10),
                tweet_fields=['created_at', 'author_id', 'public_metrics']
            )
            
            items = []
            if tweets.data:
                for tweet in tweets.data:
                    items.append({
                        "type": "twitter_post",
                        "content": {
                            "title": f"Tweet by @{tweet.author_id}",
                            "description": tweet.text,
                            "author_id": str(tweet.author_id),
                            "created_at": str(tweet.created_at),
                            "metrics": tweet.public_metrics
                        },
                        "sources": [{
                            "source_name": "Twitter API",
                            "url": f"https://twitter.com/i/web/status/{tweet.id}",
                            "timestamp": str(tweet.created_at),
                            "reliability_score": 0.8
                        }],
                        "system_confidence": "medium",
                        "confidence_score": 0.7
                    })
            return items
        except Exception as e:
            print(f"Twitter search error: {e}")
            return []


class NewsSource:
    """NewsAPI integration"""
    
    def __init__(self):
        self.api_key = os.getenv("NEWS_API_KEY")
    
    async def search(self, query: str, limit: int = 5) -> List[Dict]:
        """Search news for query"""
        if not self.api_key:
            return []
        
        try:
            url = "https://newsapi.org/v2/everything"
            params = {
                "q": query,
                "apiKey": self.api_key,
                "pageSize": limit,
                "sortBy": "relevancy"
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            items = []
            for article in data.get("articles", [])[:limit]:
                items.append({
                    "type": "news_article",
                    "content": {
                        "title": article.get("title", ""),
                        "description": article.get("description", ""),
                        "author": article.get("author", ""),
                        "source": article.get("source", {}).get("name", ""),
                        "published_at": article.get("publishedAt", "")
                    },
                    "sources": [{
                        "source_name": "NewsAPI",
                        "url": article.get("url", ""),
                        "timestamp": article.get("publishedAt", ""),
                        "reliability_score": 0.8
                    }],
                    "system_confidence": "high",
                    "confidence_score": 0.8
                })
            return items
        except Exception as e:
            print(f"News search error: {e}")
            return []


class WHOISSource:
    """WHOIS lookup using python-whois"""
    
    async def lookup(self, domain: str) -> List[Dict]:
        """Lookup WHOIS data for domain"""
        if whois is None:
            return []
        
        try:
            # Extract domain from email if needed
            if "@" in domain:
                domain = domain.split("@")[1]
            
            w = whois.whois(domain)
            
            if w.domain_name:
                return [{
                    "type": "domain_info",
                    "content": {
                        "title": f"WHOIS: {domain}",
                        "description": f"Domain registration information for {domain}",
                        "domain": domain,
                        "registrar": str(w.registrar) if w.registrar else "",
                        "creation_date": str(w.creation_date[0]) if w.creation_date else "",
                        "expiration_date": str(w.expiration_date[0]) if w.expiration_date else "",
                        "name_servers": w.name_servers if w.name_servers else []
                    },
                    "sources": [{
                        "source_name": "WHOIS",
                        "url": f"https://whois.net/{domain}",
                        "timestamp": str(w.creation_date[0]) if w.creation_date else "",
                        "reliability_score": 0.9
                    }],
                    "system_confidence": "high",
                    "confidence_score": 0.9
                }]
        except Exception as e:
            print(f"WHOIS lookup error: {e}")
        
        return []
