# AgentOSINT - Technology Stack

## Languages
- **Python 3.12** - Backend development
- **JavaScript (ES6+)** - Frontend interactivity
- **HTML5** - Frontend structure
- **CSS3** - Frontend styling

## Frameworks & Libraries

### Backend
- **FastAPI** - Modern, fast web framework for building APIs
- **Uvicorn** - ASGI server for running FastAPI
- **SQLAlchemy** - Python SQL toolkit and ORM
- **Alembic** - Database migration tool
- **Pydantic** - Data validation using Python type annotations
- **python-dotenv** - Environment variable management

### Frontend
- **Vanilla JavaScript** - No framework, pure JS for simplicity
- **Fetch API** - HTTP requests
- **DOM API** - Dynamic UI updates

### AI & ML
- **Anthropic SDK** - Claude AI API client
- **sentence-transformers** - Semantic embeddings (optional)
- **chromadb** - Vector database for semantic search (optional)

### Data Processing
- **python-whois** - WHOIS domain lookups
- **praw** - Reddit API wrapper
- **tweepy** - Twitter/X API wrapper
- **requests** - HTTP library for API calls
- **httpx** - Async HTTP client

### Utilities
- **python-jose** - JWT token handling
- **passlib** - Password hashing
- **psutil** - System and process utilities
- **python-multipart** - Form data handling

## Databases
- **SQLite** - Local development database (primary)
- **PostgreSQL** - Production-ready option (via Docker)
- **ChromaDB** - Vector database for semantic search (optional)

## APIs & External Services

### AI Services
- **Anthropic Claude API** - AI reasoning, entity extraction, analysis, report generation

### Data Sources
- **Reddit API** - Social media intelligence
- **Twitter/X API** - Social media intelligence  
- **NewsAPI** - News article collection
- **WHOIS** - Domain registration data (via python-whois library)

### Optional/Planned
- **TinyFish Mino API** - Agent orchestration (optional)
- **Yutori API** - Agent workflows (optional)
- **Auth0** - Authentication (optional, can use JWT)

## Platforms & Tools

### Development
- **Git** - Version control
- **Docker** - Containerization (optional, for PostgreSQL/Redis)
- **Docker Compose** - Multi-container orchestration

### Deployment
- **Local Development** - SQLite-based, no cloud required
- **Production Ready** - Can deploy to AWS, GCP, Azure, etc.

## Cloud Services (Optional/Planned)
- **AWS** - Lambda, API Gateway, DynamoDB, S3, EventBridge (for production scaling)
- **Not Required** - System works completely locally for demo

## Development Tools
- **Python Virtual Environment** - Dependency isolation
- **pip** - Package management
- **curl** - API testing
- **Browser DevTools** - Frontend debugging

## Architecture Patterns
- **Multi-Agent System** - Orchestrated autonomous agents
- **Event-Driven Architecture** - Agent coordination
- **RESTful API** - Standard HTTP endpoints
- **Async/Await** - Asynchronous programming for parallel execution
- **Human-in-the-Loop** - User feedback integration

## Data Formats
- **JSON** - API communication
- **SQL** - Database queries
- **Environment Variables** - Configuration (.env)

## Security
- **JWT** - Token-based authentication
- **CORS** - Cross-origin resource sharing
- **Environment Variables** - Secure API key storage

---

## Complete List for Devpost Submission

**Languages:** Python, JavaScript, HTML, CSS

**Frameworks:** FastAPI, Uvicorn, SQLAlchemy

**Libraries:** Pydantic, python-dotenv, praw, tweepy, requests, httpx, python-whois, Anthropic SDK

**Databases:** SQLite, PostgreSQL (optional), ChromaDB (optional)

**APIs:** Anthropic Claude API, Reddit API, Twitter/X API, NewsAPI

**Tools:** Git, Docker, Docker Compose

**Platforms:** Local development (SQLite), Cloud-ready (AWS/GCP/Azure compatible)
