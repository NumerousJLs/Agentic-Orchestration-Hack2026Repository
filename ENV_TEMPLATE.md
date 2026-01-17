# .env File Template

Copy this template into your `.env` file and fill in your actual API keys.

```bash
# ============================================
# REQUIRED - Core API Keys
# ============================================

# Anthropic Claude API (REQUIRED - You have Claude Pro)
# Get from: https://console.anthropic.com/ → API Keys
ANTHROPIC_API_KEY=sk-ant-api03-...

# ============================================
# AGENT ORCHESTRATION (You have these!)
# ============================================

# TinyFish Mino API (You have this + credits)
TINYFISH_API_KEY=your_tinyfish_key_here

# Yutori API (You have hackathon key)
YUTORI_API_KEY=your_yutori_key_here

# ============================================
# AUTHENTICATION
# ============================================

# Auth0 (You created account - get credentials from dashboard)
# Dashboard: https://manage.auth0.com/ → Applications → Create Application
AUTH0_DOMAIN=your-tenant.auth0.com
AUTH0_CLIENT_ID=your_client_id_here
AUTH0_CLIENT_SECRET=your_client_secret_here

# OR use simple JWT for local demo (easier - no Auth0 needed)
JWT_SECRET=your-random-secret-key-min-32-characters-long
JWT_ALGORITHM=HS256

# ============================================
# DATA SOURCE APIs
# ============================================

# Reddit API (Fill out form - use script type)
# Get from: https://www.reddit.com/prefs/apps → Create App
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_CLIENT_SECRET=your_reddit_secret
REDDIT_USER_AGENT=OSINTInvestigation/1.0

# Twitter/X API (Submit application with use case description)
# Get from: https://developer.twitter.com/ → Apply for access
TWITTER_API_KEY=your_twitter_api_key
TWITTER_API_SECRET=your_twitter_api_secret
TWITTER_BEARER_TOKEN=your_twitter_bearer_token

# NewsAPI (You have this)
# Get from: https://newsapi.org/ → Dashboard
NEWS_API_KEY=your_newsapi_key

# WHOIS - Using python-whois library (no API key needed)
# Just install: pip install python-whois
# No configuration needed

# ============================================
# DATABASE (Local - SQLite)
# ============================================

DATABASE_URL=sqlite:///./osint.db

# ============================================
# APPLICATION CONFIG
# ============================================

FRONTEND_URL=http://localhost:3000
BACKEND_URL=http://localhost:8000
ENVIRONMENT=development
```

## Quick Fill Guide

### ✅ You Already Have (Fill These In):

1. **ANTHROPIC_API_KEY** - From Claude Pro console
2. **TINYFISH_API_KEY** - Your TinyFish key
3. **YUTORI_API_KEY** - Your Yutori hackathon key
4. **NEWS_API_KEY** - Your NewsAPI key

### ⚠️ Need to Get:

5. **AUTH0_DOMAIN, AUTH0_CLIENT_ID, AUTH0_CLIENT_SECRET** - From Auth0 dashboard
   - OR use JWT_SECRET instead (simpler for local demo)

6. **REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET** - From Reddit app creation

7. **TWITTER_API_KEY, TWITTER_API_SECRET, TWITTER_BEARER_TOKEN** - From Twitter developer portal

### ✅ Can Leave Empty (Will Use Mock Data):

- All Twitter/Reddit keys (if not available, system uses mock data)
- Auth0 (if using JWT_SECRET instead)

## Minimum Working Configuration

For a working demo, you only need:

```bash
ANTHROPIC_API_KEY=sk-ant-api03-...
DATABASE_URL=sqlite:///./osint.db
FRONTEND_URL=http://localhost:3000
BACKEND_URL=http://localhost:8000
ENVIRONMENT=development
```

Everything else will use mock data or defaults!
