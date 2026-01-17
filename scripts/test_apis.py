"""
Test API keys and connections
"""
import os
import sys
from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

load_dotenv()


def test_anthropic():
    """Test Anthropic API"""
    api_key = os.getenv('ANTHROPIC_API_KEY')
    if not api_key:
        return False, "ANTHROPIC_API_KEY not found"
    
    try:
        from anthropic import Anthropic
        client = Anthropic(api_key=api_key)
        response = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=10,
            messages=[{"role": "user", "content": "Say 'test'"}]
        )
        return True, "✅ Anthropic API works!"
    except Exception as e:
        return False, f"❌ Anthropic API failed: {e}"


def test_tinyfish():
    """Test TinyFish API"""
    api_key = os.getenv('TINYFISH_API_KEY')
    if not api_key:
        return False, "TINYFISH_API_KEY not found"
    return True, "✅ TinyFish API key found"


def test_yutori():
    """Test Yutori API"""
    api_key = os.getenv('YUTORI_API_KEY')
    if not api_key:
        return False, "YUTORI_API_KEY not found"
    return True, "✅ Yutori API key found"


def test_newsapi():
    """Test NewsAPI"""
    api_key = os.getenv('NEWS_API_KEY')
    if not api_key:
        return False, "NEWS_API_KEY not found"
    try:
        import requests
        response = requests.get(
            "https://newsapi.org/v2/top-headlines",
            params={"apiKey": api_key, "country": "us", "pageSize": 1},
            timeout=10
        )
        if response.status_code == 200:
            return True, "✅ NewsAPI works!"
        else:
            return False, f"❌ NewsAPI failed: {response.status_code}"
    except Exception as e:
        return False, f"❌ NewsAPI error: {e}"


def test_reddit():
    """Test Reddit API"""
    client_id = os.getenv('REDDIT_CLIENT_ID')
    client_secret = os.getenv('REDDIT_CLIENT_SECRET')
    if not client_id or not client_secret:
        return False, "Reddit credentials not found"
    try:
        import praw
        reddit = praw.Reddit(
            client_id=client_id,
            client_secret=client_secret,
            user_agent=os.getenv('REDDIT_USER_AGENT', 'OSINTInvestigation/1.0')
        )
        # Test connection
        _ = reddit.subreddit("test").id
        return True, "✅ Reddit API works!"
    except Exception as e:
        return False, f"❌ Reddit API error: {e}"


def test_twitter():
    """Test Twitter API"""
    bearer_token = os.getenv('TWITTER_BEARER_TOKEN')
    if not bearer_token:
        return False, "TWITTER_BEARER_TOKEN not found"
    return True, "✅ Twitter API key found (not tested)"


if __name__ == "__main__":
    print("Testing API keys...\n")
    
    tests = [
        ("Anthropic", test_anthropic),
        ("TinyFish", test_tinyfish),
        ("Yutori", test_yutori),
        ("NewsAPI", test_newsapi),
        ("Reddit", test_reddit),
        ("Twitter", test_twitter),
    ]
    
    results = []
    for name, test_func in tests:
        success, message = test_func()
        status = "✅" if success else "❌"
        print(f"{status} {name}: {message}")
        results.append(success)
    
    print(f"\n{'='*50}")
    print(f"Total: {sum(results)}/{len(results)} APIs configured")
    
    if all(results):
        print("🎉 All APIs ready!")
    else:
        print("⚠️  Some APIs need configuration")
        print("\nNote: Missing APIs will use mock data for demo")
