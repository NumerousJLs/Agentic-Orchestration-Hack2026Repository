# AgentOSINT - Complete Technical Specification

**Version:** 1.0.0  
**Last Updated:** 2026-01-17  
**Status:** Production-Ready for Hackathon Demo

---

## Table of Contents

1. [System Overview](#system-overview)
2. [Architecture](#architecture)
3. [Component Specifications](#component-specifications)
4. [API Specifications](#api-specifications)
5. [Database Schema](#database-schema)
6. [Agent Specifications](#agent-specifications)
7. [Data Flow](#data-flow)
8. [Error Handling](#error-handling)
9. [Security](#security)
10. [Performance Requirements](#performance-requirements)
11. [Known Issues & Bugs](#known-issues--bugs)
12. [Testing Strategy](#testing-strategy)
13. [Code Structure](#code-structure)
14. [Dependencies](#dependencies)
15. [Configuration](#configuration)
16. [Deployment](#deployment)

---

## System Overview

### Purpose
AgentOSINT is a multi-agent OSINT investigation platform that automates intelligence gathering, analysis, and reporting. It orchestrates five specialized AI agents to complete comprehensive investigations in 30-60 seconds.

### Key Features
- Multi-agent orchestration with parallel execution
- Human-in-the-loop feedback system
- Real-time progress tracking
- Transparent provenance tracking
- AI-powered analysis using Claude
- Confidence scoring and validation

### Technology Stack
- **Backend:** Python 3.12, FastAPI, SQLAlchemy, Uvicorn
- **Frontend:** HTML5, JavaScript (ES6+), CSS3
- **Database:** SQLite (local), PostgreSQL (production option)
- **AI:** Anthropic Claude API (claude-3-5-sonnet-20241022)
- **Data Sources:** Reddit API, Twitter/X API, NewsAPI, WHOIS

---

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend (HTML/JS)                     │
│                    http://localhost:3001                     │
└──────────────────────────┬──────────────────────────────────┘
                            │ HTTP/REST
                            │
┌──────────────────────────▼──────────────────────────────────┐
│                    FastAPI Backend                            │
│                  http://localhost:8000                          │
│  ┌────────────────────────────────────────────────────────┐  │
│  │              API Layer (REST Endpoints)                 │  │
│  │  - /api/investigations                                  │  │
│  │  - /api/investigations/{id}/evidence                    │  │
│  │  - /api/investigations/{id}/feedback                    │  │
│  │  - /api/investigations/{id}/report                      │  │
│  └──────────────────┬─────────────────────────────────────┘  │
│                       │                                        │
│  ┌────────────────────▼────────────────────────────────────┐  │
│  │            Orchestrator (LocalOrchestrator)              │  │
│  │  - Coordinates agent execution                          │  │
│  │  - Manages agent lifecycle                              │  │
│  │  - Handles error recovery                               │  │
│  └────┬──────┬──────┬──────┬──────┬────────────────────────┘  │
│       │      │      │      │      │                            │
│  ┌────▼──┐ ┌─▼───┐ ┌─▼───┐ ┌─▼───┐ ┌─▼────┐                   │
│  │Coll.  │ │Corr.│ │Anal.│ │Val. │ │Rep.  │                   │
│  │Agent  │ │Agent│ │Agent│ │Agent│ │Agent │                   │
│  └───┬───┘ └──┬──┘ └──┬──┘ └──┬──┘ └───┬──┘                   │
│      │        │       │       │        │                       │
│  ┌───▼────────▼───────▼───────▼───────▼──────┐                │
│  │         Service Layer                      │                │
│  │  - AnthropicClient (Claude API)            │                │
│  │  - DataSources (Reddit, Twitter, News,     │                │
│  │     WHOIS)                                  │                │
│  │  - VectorDB (ChromaDB, optional)           │                │
│  └──────────────────┬─────────────────────────┘                │
│                     │                                                 │
│  ┌─────────────────▼─────────────────────────┐                      │
│  │         Database Layer (SQLAlchemy)       │                      │
│  │  - Investigation                          │                      │
│  │  - EvidenceItem                            │                      │
│  │  - UserFeedback                            │                      │
│  └───────────────────────────────────────────┘                      │
└─────────────────────────────────────────────────────────────────────┘
```

### Component Interaction Flow

```
User Request
    │
    ▼
FastAPI Endpoint
    │
    ▼
Background Task (Orchestrator)
    │
    ├─► Collection Agent (parallel sources)
    │   ├─► RedditSource
    │   ├─► TwitterSource
    │   ├─► NewsSource
    │   └─► WHOISSource
    │
    ├─► Correlation Agent (parallel with Analysis)
    │   └─► AnthropicClient.extract_entities()
    │
    ├─► Analysis Agent (parallel with Correlation)
    │   └─► AnthropicClient.generate_insights()
    │
    ├─► Validation Agent
    │   └─► calculate_system_confidence()
    │
    └─► Reporting Agent (on-demand)
        └─► AnthropicClient.generate_summary()
```

---

## Component Specifications

### 1. FastAPI Application (`backend/main.py`)

**Purpose:** Main application entry point

**Key Components:**
- FastAPI app instance
- CORS middleware configuration
- Request logging middleware
- Health and status endpoints
- Router registration

**Configuration:**
- Port: 8000 (configurable via environment)
- Host: 0.0.0.0 (all interfaces)
- Reload: Enabled for development
- Log Level: INFO

**Endpoints:**
- `GET /` - Root endpoint with API info
- `GET /health` - Health check (database connectivity)
- `GET /status` - System status (uptime, memory, CPU)
- `GET /docs` - Swagger UI documentation

**Lifespan Events:**
- Startup: Initialize database
- Shutdown: Log shutdown event

**CORS Configuration:**
```python
allow_origins = [
    "http://localhost:3000",
    "http://localhost:3001",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:3001",
    "http://localhost:8080",
    "http://127.0.0.1:8080"
]
allow_credentials = True
allow_methods = ["*"]
allow_headers = ["*"]
```

### 2. Database Layer (`backend/database/`)

#### Database Connection (`db.py`)

**Engine Configuration:**
- Default: SQLite (`sqlite:///./osint.db`)
- Production: PostgreSQL (via `DATABASE_URL` env var)
- Connection pooling: Enabled
- Thread safety: Configured for SQLite

**Session Management:**
- `SessionLocal`: Factory for database sessions
- `get_db()`: Dependency injection for FastAPI routes
- Auto-close sessions after request

**Initialization:**
- `init_db()`: Creates all tables on startup
- Uses SQLAlchemy `Base.metadata.create_all()`

#### Database Models (`models.py`)

**Investigation Model:**
```python
{
    "investigation_id": str (UUID, primary key),
    "user_id": str (indexed, default: "demo_user"),
    "target_type": str,  # "person" | "domain" | "email" | "username"
    "target_value": str,
    "status": str,  # "started" | "in_progress" | "completed" | "failed"
    "focus_areas": JSON,  # List[str]
    "created_at": DateTime,
    "updated_at": DateTime,
    "completed_at": DateTime (nullable),
    "agent_states": JSON  # Dict[str, str] - agent status tracking
}
```

**EvidenceItem Model:**
```python
{
    "evidence_id": str (UUID, primary key),
    "investigation_id": str (indexed),
    "type": str,  # "reddit_post" | "twitter_post" | "news_article" | "domain_info" | etc.
    "content": JSON,  # {
        #   "title": str,
        #   "description": str,
        #   "metadata": dict
        # }
    "sources": JSON,  # List[{
        #   "source_name": str,
        #   "url": str,
        #   "timestamp": str,
        #   "reliability_score": float (0.0-1.0)
        # }]
    "system_confidence": str,  # "high" | "medium" | "low"
    "confidence_score": float (0.0-1.0),
    "user_confidence": str (nullable),  # "high" | "medium" | "low"
    "user_verified": bool (nullable),
    "user_notes": Text (nullable),
    "correlation_count": int (default: 0),
    "correlated_evidence_ids": JSON (default: []),
    "created_at": DateTime,
    "updated_at": DateTime,
    "feedback_history": JSON (default: [])
}
```

**UserFeedback Model:**
```python
{
    "feedback_id": str (UUID, primary key),
    "investigation_id": str (indexed),
    "evidence_id": str (indexed),
    "user_id": str (default: "demo_user"),
    "user_confidence": str,  # "high" | "medium" | "low"
    "user_verified": bool,
    "user_notes": Text (nullable),
    "trigger_research": bool (default: False),
    "research_task_id": str (nullable),
    "created_at": DateTime
}
```

### 3. API Layer (`backend/api/`)

#### Investigations API (`investigations.py`)

**POST /api/investigations**
- **Purpose:** Create new investigation
- **Request Body:**
  ```json
  {
    "target": {
      "type": "person" | "domain" | "email" | "username",
      "value": "string"
    },
    "focus_areas": ["social_media", "news", "public_records"],
    "user_id": "string" (optional, default: "demo_user")
  }
  ```
- **Response:**
  ```json
  {
    "investigation_id": "uuid",
    "status": "started",
    "estimated_completion": "ISO8601 timestamp"
  }
  ```
- **Behavior:**
  - Creates investigation record in database
  - Starts background task with orchestrator
  - Returns immediately (non-blocking)
  - Status: 200 OK

**GET /api/investigations/{investigation_id}**
- **Purpose:** Get investigation status and progress
- **Response:**
  ```json
  {
    "investigation_id": "uuid",
    "status": "started" | "in_progress" | "completed" | "failed",
    "progress": {
      "collection": 0.0 | 0.5 | 1.0,
      "correlation": 0.0 | 0.5 | 1.0,
      "analysis": 0.0 | 0.5 | 1.0,
      "validation": 0.0 | 0.5 | 1.0,
      "reporting": 0.0 | 0.5 | 1.0
    },
    "agents_status": {
      "collection_agent": "pending" | "running" | "completed",
      "correlation_agent": "pending" | "running" | "completed",
      "analysis_agent": "pending" | "running" | "completed",
      "validation_agent": "pending" | "running" | "completed",
      "reporting_agent": "pending" | "running" | "completed"
    },
    "created_at": "ISO8601",
    "updated_at": "ISO8601"
  }
  ```
- **Error Responses:**
  - 404: Investigation not found

#### Evidence API (`evidence.py`)

**GET /api/investigations/{investigation_id}/evidence**
- **Purpose:** Get evidence items for investigation
- **Query Parameters:**
  - `confidence`: Optional filter ("high" | "medium" | "low")
  - `verified`: Optional filter (true | false)
- **Response:**
  ```json
  {
    "evidence_items": [
      {
        "evidence_id": "uuid",
        "type": "string",
        "content": {
          "title": "string",
          "description": "string",
          "metadata": {}
        },
        "sources": [{
          "source_name": "string",
          "url": "string",
          "timestamp": "string",
          "reliability_score": 0.0-1.0
        }],
        "system_confidence": "high" | "medium" | "low",
        "confidence_score": 0.0-1.0,
        "user_confidence": "high" | "medium" | "low" | null,
        "user_verified": true | false | null,
        "correlation_count": 0,
        "correlated_evidence_ids": [],
        "created_at": "ISO8601",
        "updated_at": "ISO8601"
      }
    ],
    "total_count": 0,
    "high_confidence_count": 0,
    "medium_confidence_count": 0,
    "low_confidence_count": 0
  }
  ```

#### Feedback API (`feedback.py`)

**POST /api/investigations/{investigation_id}/evidence/{evidence_id}/feedback**
- **Purpose:** Submit user feedback for evidence item
- **Request Body:**
  ```json
  {
    "user_confidence": "high" | "medium" | "low",
    "user_verified": true | false,
    "user_notes": "string" (optional),
    "trigger_research": true | false
  }
  ```
- **Response:**
  ```json
  {
    "feedback_id": "uuid",
    "status": "recorded",
    "research_triggered": true | false,
    "message": "string"
  }
  ```
- **Behavior:**
  - Updates evidence item with user feedback
  - Adds to feedback history
  - Optionally triggers additional research
  - Status: 200 OK

**POST /api/investigations/{investigation_id}/research**
- **Purpose:** Manually trigger research for evidence items
- **Request Body:**
  ```json
  {
    "evidence_ids": ["uuid1", "uuid2"],
    "research_focus": "verify" | "expand" | "corroborate",
    "priority": "high" | "medium" | "low"
  }
  ```
- **Response:**
  ```json
  {
    "research_task_id": "uuid",
    "status": "queued",
    "estimated_completion": "ISO8601"
  }
  ```

#### Reports API (`reports.py`)

**GET /api/investigations/{investigation_id}/report**
- **Purpose:** Get comprehensive investigation report
- **Response:**
  ```json
  {
    "report_id": "uuid",
    "investigation_id": "uuid",
    "summary": "string",
    "key_findings": ["string"],
    "confidence_distribution": {
      "high": 0,
      "medium": 0,
      "low": 0,
      "user_verified": 0
    },
    "sections": {
      "executive_summary": "string",
      "high_confidence_items": [...],
      "medium_confidence_items": [...],
      "low_confidence_items": [...],
      "user_verified_items": [...]
    },
    "generated_at": "ISO8601"
  }
  ```

### 4. Orchestrator (`backend/services/orchestrator.py`)

**Class:** `LocalOrchestrator`

**Purpose:** Coordinates multi-agent investigation workflow

**Key Methods:**

**`start_investigation(investigation_id, target, focus_areas)`**
- **Flow:**
  1. Update investigation status to "in_progress"
  2. Phase 1: Collection Agent (5-20 seconds)
     - Runs all data source collections in parallel
     - Saves evidence items to database
  3. Phase 2: Correlation Agent (20-35 seconds, parallel with Analysis)
     - Extracts entities using Claude
     - Finds correlations between evidence
  4. Phase 3: Analysis Agent (20-35 seconds, parallel with Correlation)
     - Generates insights using Claude
     - Analyzes patterns
  5. Phase 4: Validation Agent (35-45 seconds)
     - Calculates confidence scores
     - Updates all evidence items
  6. Mark investigation as "completed"

**`trigger_research(investigation_id, evidence_id, user_confidence, user_notes, research_focus, priority)`**
- **Purpose:** Trigger additional research based on user feedback
- **Behavior:**
  - If user_confidence == "low": Verify evidence (search additional sources)
  - If user_confidence == "medium": Find corroborating sources
  - Re-runs correlation and analysis on new data

**Error Handling:**
- Catches exceptions and marks investigation as "failed"
- Logs all errors with full stack traces
- Ensures database session is closed in finally block

### 5. Agent Specifications

#### Collection Agent (`backend/agents/collection_agent.py`)

**Class:** `CollectionAgent`

**Purpose:** Gather data from multiple OSINT sources

**Data Sources:**
- RedditSource: Reddit API via praw
- TwitterSource: Twitter/X API via tweepy
- NewsSource: NewsAPI via requests
- WHOISSource: WHOIS lookups via python-whois

**Method: `run(investigation_id, target, focus_areas, db)`**
- **Input:**
  - `investigation_id`: str
  - `target`: dict with "type" and "value"
  - `focus_areas`: List[str] - ["social_media", "news", "public_records"]
  - `db`: SQLAlchemy Session
- **Process:**
  1. Determine which sources to query based on focus_areas
  2. Create async tasks for each source
  3. Run all tasks in parallel using `asyncio.gather()`
  4. Handle exceptions gracefully (fallback to mock data)
  5. Save evidence items to database
  6. Return evidence count and IDs
- **Output:**
  ```python
  {
    "evidence_count": int,
    "evidence_ids": List[str],
    "evidence_items": List[Dict]
  }
  ```

**Method: `verify_evidence(investigation_id, evidence_item, db)`**
- **Purpose:** Search additional sources to verify evidence
- **Behavior:** Queries all available sources with evidence content

**Method: `find_corroborating_sources(investigation_id, evidence_item, db)`**
- **Purpose:** Find additional sources that support evidence
- **Behavior:** Same as verify_evidence (can be enhanced)

**Fallback Strategy:**
- If API fails or returns empty: Use `generate_mock_evidence()`
- Mock data ensures demo always works

#### Correlation Agent (`backend/agents/correlation_agent.py`)

**Class:** `CorrelationAgent`

**Purpose:** Find connections and relationships between evidence items

**Dependencies:**
- AnthropicClient: For entity extraction
- VectorDB: For semantic search (optional, currently not fully utilized)

**Method: `run(investigation_id, evidence_ids, db)`**
- **Process:**
  1. Load all evidence items for investigation
  2. Extract entities from each evidence item using Claude
  3. Build entity map (group by value)
  4. Find correlations by checking shared entities
  5. Update evidence items with correlation data
- **Output:**
  ```python
  {
    "correlations": [{
      "evidence_id_1": str,
      "evidence_id_2": str,
      "shared_entities": List[Dict],
      "correlation_strength": int
    }]
  }
  ```

**Method: `_extract_entities(evidence_item)`**
- Uses AnthropicClient.extract_entities()
- Extracts: people, organizations, locations, dates, emails, usernames
- Returns list of entity dicts

**Method: `_find_correlations(evidence_items, entities)`**
- Compares all pairs of evidence items
- Finds shared entities
- Returns correlation list

**Method: `_find_shared_entities(item1, item2, entity_map)`**
- Simple text-based matching
- Checks if entity values appear in both items' text

#### Analysis Agent (`backend/agents/analysis_agent.py`)

**Class:** `AnalysisAgent`

**Purpose:** Analyze evidence and generate insights

**Dependencies:**
- AnthropicClient: For insight generation

**Method: `run(investigation_id, evidence_ids, db)`**
- **Process:**
  1. Load evidence items
  2. Generate insights using Claude
  3. Analyze patterns (platform distribution, source count)
- **Output:**
  ```python
  {
    "insights": List[str],
    "patterns": {
      "platform_distribution": Dict[str, int],
      "time_distribution": Dict,
      "source_count": int
    }
  }
  ```

**Method: `_generate_insights(evidence_items)`**
- Limits to first 10 items for Claude API
- Creates evidence summary
- Calls AnthropicClient.generate_insights()
- Returns list of insight strings

**Method: `_analyze_patterns(evidence_items)`**
- Counts sources by platform
- Calculates total source count
- Returns pattern dictionary

#### Validation Agent (`backend/agents/validation_agent.py`)

**Class:** `ValidationAgent`

**Purpose:** Calculate confidence scores for evidence items

**Dependencies:**
- `utils.confidence_calculator.calculate_system_confidence()`

**Method: `run(investigation_id, db)`**
- **Process:**
  1. Load all evidence items
  2. For each item: Calculate confidence
  3. Update item with confidence level and score
  4. Commit to database
- **Output:**
  ```python
  {
    "validated_count": int,
    "high_confidence": int,
    "medium_confidence": int,
    "low_confidence": int
  }
  ```

#### Reporting Agent (`backend/agents/reporting_agent.py`)

**Class:** `ReportingAgent`

**Purpose:** Generate comprehensive investigation reports

**Dependencies:**
- AnthropicClient: For summary and findings generation

**Method: `generate_report(investigation, evidence_items)`**
- **Process:**
  1. Separate evidence by confidence level
  2. Generate executive summary using Claude
  3. Generate key findings using Claude
  4. Format evidence items for report
- **Output:** Complete report dictionary (see Reports API)

**Method: `_generate_summary(investigation, evidence_items)`**
- Calls AnthropicClient.generate_summary()
- Returns summary string

**Method: `_generate_key_findings(evidence_items)`**
- Gets top 5 items by confidence score
- Calls AnthropicClient.generate_findings()
- Returns list of finding strings

**Method: `_format_evidence_items(items)`**
- Formats evidence items for report display
- Returns list of formatted dicts

### 6. Service Layer (`backend/services/`)

#### Anthropic Client (`anthropic_client.py`)

**Class:** `AnthropicClient`

**Purpose:** Interface to Anthropic Claude API

**Configuration:**
- Model: `claude-3-5-sonnet-20241022`
- API Key: From `ANTHROPIC_API_KEY` environment variable
- Fallback: Mock responses if API key not found

**Methods:**

**`extract_entities(text: str)`**
- **Purpose:** Extract entities from text
- **Prompt:** Structured prompt requesting JSON with entity list
- **Response Parsing:** Extracts JSON from markdown code blocks
- **Fallback:** Returns empty entities list

**`generate_insights(evidence_summary: List[Dict])`**
- **Purpose:** Generate insights from evidence
- **Input:** List of evidence summaries (limited to 10 items)
- **Output:** `{"insights": List[str]}`

**`generate_summary(target_type, target_value, evidence_count, high_count, user_verified_count)`**
- **Purpose:** Generate executive summary
- **Output:** `{"summary": str}`

**`generate_findings(findings_text: List[str])`**
- **Purpose:** Summarize findings into key points
- **Output:** `{"findings": List[str]}`

**Error Handling:**
- All methods catch exceptions
- Return mock/default responses on error
- Log errors but don't fail investigation

#### Data Sources (`data_sources.py`)

**Classes:**
- `RedditSource`
- `TwitterSource`
- `NewsSource`
- `WHOISSource`

**Common Interface:**
- `search(query: str, limit: int = 5) -> List[Dict]` (or `lookup()` for WHOIS)

**RedditSource:**
- Uses `praw` library
- Searches all subreddits
- Returns: List of dicts with type="reddit_post"
- Reliability score: 0.7

**TwitterSource:**
- Uses `tweepy` library
- `wait_on_rate_limit=False` (prevents 858-second sleeps)
- Searches recent tweets
- Returns: List of dicts with type="twitter_post"
- Reliability score: 0.8

**NewsSource:**
- Uses `requests` library
- Calls NewsAPI v2/everything endpoint
- Returns: List of dicts with type="news_article"
- Reliability score: 0.8

**WHOISSource:**
- Uses `python-whois` library
- Extracts domain from email if needed
- Returns: List with single dict, type="domain_info"
- Reliability score: 0.9

**Error Handling:**
- All sources catch exceptions
- Return empty list on error
- Log errors but don't fail

#### Vector Database (`vector_db.py`)

**Class:** `VectorDB`

**Purpose:** Semantic search and knowledge correlation (optional)

**Status:** Currently optional due to ChromaDB/numpy compatibility issues

**Configuration:**
- Path: `./data/chroma_db`
- Collection: "osint_evidence"
- Space: cosine similarity

**Methods:**
- `store_embedding(evidence_id, text, metadata)`
- `find_similar(text, n_results=5)`

**Note:** Vector DB is initialized but not actively used in current implementation. Correlation uses simple text matching instead.

### 7. Utilities (`backend/utils/`)

#### Logger (`logger.py`)

**Purpose:** Centralized logging configuration

**Configuration:**
- Log directory: `logs/`
- Log file: `logs/osint_YYYYMMDD.log`
- Format: `%(asctime)s - %(name)s - %(levelname)s - %(message)s`
- Handlers: File + Console
- Level: INFO

**Usage:**
```python
from utils.logger import get_logger
logger = get_logger("component_name")
logger.info("Message")
logger.error("Error", exc_info=True)
```

#### Confidence Calculator (`confidence_calculator.py`)

**Function:** `calculate_system_confidence(evidence_item) -> tuple[str, float]`

**Algorithm:**
- Weighted score calculation:
  - Source count (20%): min(count/5, 1.0)
  - Source reliability (30%): Average reliability_score
  - Correlation count (20%): min(count/5, 1.0)
  - Data freshness (15%): Based on age in days
  - Source diversity (15%): Based on unique source names

**Confidence Levels:**
- High: score >= 0.7
- Medium: 0.4 <= score < 0.7
- Low: score < 0.4

**Freshness Scoring:**
- 0 days: 1.0
- 30 days: 0.8
- 90 days: 0.5
- 365 days: 0.2
- 730+ days: 0.1

**Diversity Scoring:**
- 1 source: 0.3
- 2 sources: 0.7
- 3+ sources: 1.0

#### Mock Data Generator (`mock_data.py`)

**Function:** `generate_mock_evidence(investigation_id, source_type, count=5)`

**Purpose:** Generate mock evidence for demo when APIs unavailable

**Templates:**
- reddit: Reddit post templates
- twitter: Twitter post templates
- news: News article templates
- linkedin: LinkedIn profile templates

**Variation:**
- Varies confidence scores (0.5-0.9)
- Varies timestamps (1-60 days ago)
- Cycles through title/description templates

### 8. Frontend (`frontend/index.html`)

**Technology:** Vanilla HTML/CSS/JavaScript (no framework)

**Key Features:**
- Single-page application
- Real-time polling (every 2 seconds)
- Form state preservation during updates
- Responsive design

**JavaScript Components:**

**API Client:**
- Base URL: `http://localhost:8000/api`
- Uses Fetch API
- Error handling with alerts

**Polling System:**
- `startPolling()`: Polls every 2 seconds
- Stops when investigation completed
- Updates progress and evidence

**Form State Management:**
- Saves form values before evidence update
- Restores values after update
- Prevents input loss during polling

**Functions:**
- `updateProgress(statusData)`: Updates progress bar and agent status
- `updateEvidence(evidenceData)`: Updates evidence grid with state preservation
- `createEvidenceCard(item)`: Creates evidence card HTML
- `submitFeedback(evidenceId)`: Submits user feedback

---

## API Specifications

### Complete API Reference

#### Base URL
`http://localhost:8000/api`

#### Authentication
Currently: None (demo mode)  
Future: JWT tokens or Auth0

#### Endpoints

**1. POST /api/investigations**
```http
POST /api/investigations
Content-Type: application/json

{
  "target": {
    "type": "person",
    "value": "John Doe"
  },
  "focus_areas": ["social_media", "news"],
  "user_id": "demo_user"
}

Response: 200 OK
{
  "investigation_id": "uuid",
  "status": "started",
  "estimated_completion": "2026-01-17T00:00:00Z"
}
```

**2. GET /api/investigations/{investigation_id}**
```http
GET /api/investigations/{investigation_id}

Response: 200 OK
{
  "investigation_id": "uuid",
  "status": "completed",
  "progress": {
    "collection": 1.0,
    "correlation": 1.0,
    "analysis": 1.0,
    "validation": 1.0,
    "reporting": 0.0
  },
  "agents_status": {
    "collection_agent": "completed",
    "correlation_agent": "completed",
    "analysis_agent": "completed",
    "validation_agent": "completed",
    "reporting_agent": "pending"
  },
  "created_at": "2026-01-17T00:00:00Z",
  "updated_at": "2026-01-17T00:00:10Z"
}

Error: 404 Not Found
{
  "detail": "Investigation not found"
}
```

**3. GET /api/investigations/{investigation_id}/evidence**
```http
GET /api/investigations/{investigation_id}/evidence?confidence=high&verified=true

Response: 200 OK
{
  "evidence_items": [...],
  "total_count": 14,
  "high_confidence_count": 5,
  "medium_confidence_count": 6,
  "low_confidence_count": 3
}
```

**4. POST /api/investigations/{investigation_id}/evidence/{evidence_id}/feedback**
```http
POST /api/investigations/{investigation_id}/evidence/{evidence_id}/feedback
Content-Type: application/json

{
  "user_confidence": "high",
  "user_verified": true,
  "user_notes": "Verified this is accurate",
  "trigger_research": false
}

Response: 200 OK
{
  "feedback_id": "uuid",
  "status": "recorded",
  "research_triggered": false,
  "message": "Feedback recorded."
}
```

**5. GET /api/investigations/{investigation_id}/report**
```http
GET /api/investigations/{investigation_id}/report

Response: 200 OK
{
  "report_id": "uuid",
  "investigation_id": "uuid",
  "summary": "Executive summary text...",
  "key_findings": ["Finding 1", "Finding 2"],
  "confidence_distribution": {...},
  "sections": {...},
  "generated_at": "2026-01-17T00:00:00Z"
}
```

---

## Database Schema

### Tables

#### investigations
```sql
CREATE TABLE investigations (
    investigation_id VARCHAR PRIMARY KEY,
    user_id VARCHAR,
    target_type VARCHAR,
    target_value VARCHAR,
    status VARCHAR DEFAULT 'started',
    focus_areas JSON,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    completed_at DATETIME,
    agent_states JSON
);

CREATE INDEX idx_investigations_user_id ON investigations(user_id);
```

#### evidence_items
```sql
CREATE TABLE evidence_items (
    evidence_id VARCHAR PRIMARY KEY,
    investigation_id VARCHAR,
    type VARCHAR,
    content JSON,
    sources JSON,
    system_confidence VARCHAR,
    confidence_score FLOAT DEFAULT 0.0,
    user_confidence VARCHAR,
    user_verified BOOLEAN,
    user_notes TEXT,
    correlation_count INTEGER DEFAULT 0,
    correlated_evidence_ids JSON,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    feedback_history JSON
);

CREATE INDEX idx_evidence_investigation_id ON evidence_items(investigation_id);
```

#### user_feedback
```sql
CREATE TABLE user_feedback (
    feedback_id VARCHAR PRIMARY KEY,
    investigation_id VARCHAR,
    evidence_id VARCHAR,
    user_id VARCHAR DEFAULT 'demo_user',
    user_confidence VARCHAR,
    user_verified BOOLEAN,
    user_notes TEXT,
    trigger_research BOOLEAN DEFAULT FALSE,
    research_task_id VARCHAR,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_feedback_investigation_id ON user_feedback(investigation_id);
CREATE INDEX idx_feedback_evidence_id ON user_feedback(evidence_id);
```

---

## Data Flow

### Investigation Flow

```
1. User submits investigation
   │
   ▼
2. POST /api/investigations
   │
   ├─► Create Investigation record (status: "started")
   │
   └─► Background task: orchestrator.start_investigation()
       │
       ├─► Phase 1: Collection Agent (5-20s)
       │   ├─► RedditSource.search() ──┐
       │   ├─► TwitterSource.search() ─┤ Parallel
       │   ├─► NewsSource.search() ────┤
       │   └─► WHOISSource.lookup() ────┘
       │   │
       │   └─► Save evidence items to DB
       │
       ├─► Phase 2: Correlation Agent (20-35s) ──┐
       │   ├─► Extract entities (Claude)          │
       │   └─► Find correlations                   │ Parallel
       │                                           │
       ├─► Phase 3: Analysis Agent (20-35s) ──────┤
       │   ├─► Generate insights (Claude)
       │   └─► Analyze patterns
       │
       ├─► Phase 4: Validation Agent (35-45s)
       │   └─► Calculate confidence scores
       │
       └─► Mark investigation as "completed"
```

### User Feedback Flow

```
1. User submits feedback
   │
   ▼
2. POST /api/investigations/{id}/evidence/{evidence_id}/feedback
   │
   ├─► Update EvidenceItem with user feedback
   │
   ├─► Add to feedback_history
   │
   └─► If trigger_research == true:
       │
       └─► Background task: orchestrator.trigger_research()
           │
           ├─► Collection Agent.verify_evidence()
           │   └─► Search additional sources
           │
           ├─► Correlation Agent.run() (on new data)
           │
           └─► Analysis Agent.run() (on new data)
```

---

## Error Handling

### Error Categories

**1. API Errors**
- **Reddit/Twitter/News API failures:**
  - Catch exception
  - Log error
  - Fallback to mock data
  - Continue investigation

**2. Database Errors**
- **Connection failures:**
  - Log error
  - Return 500 with error message
  - Health check shows "error" status

**3. Agent Errors**
- **Agent execution failures:**
  - Catch in orchestrator
  - Mark investigation as "failed"
  - Log full stack trace
  - Update agent_states

**4. Claude API Errors**
- **Rate limits / API failures:**
  - Catch exception
  - Return mock/default responses
  - Log error
  - Continue with degraded functionality

**5. Validation Errors**
- **Invalid input:**
  - FastAPI Pydantic validation
  - Returns 422 with validation errors

### Error Response Format

```json
{
  "detail": "Error message"
}
```

### Logging

All errors are logged with:
- Timestamp
- Component name
- Error message
- Full stack trace (exc_info=True)
- Investigation ID (if applicable)

---

## Security

### Current Security Measures

**1. Environment Variables**
- API keys stored in `.env` file
- `.env` excluded from git
- Loaded at application startup

**2. CORS**
- Configured for specific origins
- Credentials allowed
- All methods/headers allowed (development)

**3. Input Validation**
- Pydantic models validate all inputs
- Type checking on all API endpoints
- SQL injection prevented by SQLAlchemy ORM

**4. Database**
- SQLite file permissions (local)
- Parameterized queries (SQLAlchemy)

### Security Concerns & Recommendations

**⚠️ Current Issues:**
1. **No Authentication:** All endpoints are public
2. **No Rate Limiting:** API endpoints can be spammed
3. **CORS Too Permissive:** Allows all methods/headers
4. **No Input Sanitization:** User notes stored as-is
5. **SQL Injection Risk:** Low (using ORM), but should validate

**🔒 Recommendations:**
1. Add JWT authentication or Auth0 integration
2. Implement rate limiting (e.g., slowapi)
3. Restrict CORS to specific methods
4. Sanitize user input (HTML escaping)
5. Add request validation middleware
6. Implement API key rotation
7. Add HTTPS in production
8. Implement audit logging

---

## Performance Requirements

### Target Metrics

**Investigation Completion:**
- Target: 30-60 seconds
- Current: ~45 seconds (with mock data)
- Breakdown:
  - Collection: 5-20 seconds
  - Correlation+Analysis: 20-35 seconds (parallel)
  - Validation: 35-45 seconds

**API Response Times:**
- Health check: < 100ms
- Create investigation: < 500ms (returns immediately)
- Get investigation status: < 200ms
- Get evidence: < 300ms
- Submit feedback: < 500ms

**Concurrent Investigations:**
- Current: Sequential (one at a time)
- Recommended: Support 5-10 concurrent investigations

### Performance Optimizations

**Implemented:**
1. Parallel agent execution (Correlation + Analysis)
2. Parallel data source collection
3. Async/await throughout
4. Database connection pooling
5. Background tasks for long operations

**Recommended:**
1. Add caching for frequent queries
2. Implement database query optimization
3. Add connection pooling limits
4. Implement request queuing for high load
5. Add response compression

---

## Known Issues & Bugs

### Critical Issues

**1. Vector Database Not Used**
- **Issue:** ChromaDB has numpy 2.0 compatibility issues
- **Impact:** Correlation uses simple text matching instead of semantic search
- **Workaround:** Made VectorDB optional, correlation works but less accurate
- **Fix:** Update ChromaDB or downgrade numpy

**2. Database Session Management**
- **Issue:** Multiple database sessions in orchestrator (one per agent phase)
- **Impact:** Potential connection leaks
- **Workaround:** Sessions are closed in finally blocks
- **Fix:** Use single session or connection pool

**3. Agent State Not Persisted on Failure**
- **Issue:** If agent fails mid-execution, state may be inconsistent
- **Impact:** Investigation may show wrong progress
- **Workaround:** Error handling marks as "failed"
- **Fix:** Add transaction management

### Medium Priority Issues

**4. Frontend Polling Continues After Errors**
- **Issue:** If API returns error, polling continues indefinitely
- **Impact:** Unnecessary API calls
- **Fix:** Stop polling on 404 or 500 errors

**5. No Request Timeout**
- **Issue:** API calls can hang indefinitely
- **Impact:** User waits forever
- **Fix:** Add timeout to all HTTP requests

**6. Mock Data Always Generated**
- **Issue:** Even when APIs work, mock data may be generated
- **Impact:** Duplicate or incorrect evidence
- **Fix:** Only use mock data when API actually fails

**7. Confidence Calculation Not Using User Feedback**
- **Issue:** User feedback doesn't influence system confidence
- **Impact:** User verification ignored in scoring
- **Fix:** Incorporate user_verified into confidence calculation

### Low Priority Issues

**8. No Pagination on Evidence Endpoint**
- **Issue:** All evidence returned at once
- **Impact:** Slow with many items
- **Fix:** Add pagination (limit/offset)

**9. Report Generation Not Cached**
- **Issue:** Report regenerated on every request
- **Impact:** Unnecessary Claude API calls
- **Fix:** Cache reports in database

**10. No WebSocket Support**
- **Issue:** Frontend polls every 2 seconds
- **Impact:** Unnecessary network traffic
- **Fix:** Implement WebSocket for real-time updates

**11. Logging to Print Statements**
- **Issue:** Some components use print() instead of logger
- **Impact:** Inconsistent logging
- **Fix:** Replace all print() with logger calls

**12. No Database Migrations**
- **Issue:** Schema changes require manual updates
- **Impact:** Difficult to update production
- **Fix:** Use Alembic migrations properly

---

## Testing Strategy

### Current Testing

**Manual Testing:**
- `scripts/test_system.py` - Basic API endpoint testing
- `scripts/test_apis.py` - API key validation

**No Automated Tests:**
- No unit tests
- No integration tests
- No end-to-end tests

### Recommended Testing

**Unit Tests:**
- Test confidence calculator with various inputs
- Test mock data generator
- Test API endpoint handlers
- Test agent logic (with mocked dependencies)

**Integration Tests:**
- Test full investigation flow
- Test user feedback flow
- Test error recovery
- Test database operations

**End-to-End Tests:**
- Test complete user journey
- Test with real APIs (when available)
- Test with mock data
- Test error scenarios

**Performance Tests:**
- Load testing (multiple concurrent investigations)
- Stress testing (many evidence items)
- API response time testing

### Test Files to Create

```
tests/
├── unit/
│   ├── test_confidence_calculator.py
│   ├── test_mock_data.py
│   ├── test_anthropic_client.py
│   └── test_data_sources.py
├── integration/
│   ├── test_investigation_flow.py
│   ├── test_feedback_flow.py
│   └── test_api_endpoints.py
└── e2e/
    └── test_complete_flow.py
```

---

## Code Structure

### Directory Structure

```
AgentOSINT/
├── backend/
│   ├── main.py                 # FastAPI app entry point
│   ├── agents/                 # Agent implementations
│   │   ├── collection_agent.py
│   │   ├── correlation_agent.py
│   │   ├── analysis_agent.py
│   │   ├── validation_agent.py
│   │   └── reporting_agent.py
│   ├── api/                    # API endpoints
│   │   ├── investigations.py
│   │   ├── evidence.py
│   │   ├── feedback.py
│   │   └── reports.py
│   ├── services/               # Service layer
│   │   ├── orchestrator.py
│   │   ├── anthropic_client.py
│   │   ├── data_sources.py
│   │   └── vector_db.py
│   ├── database/               # Database layer
│   │   ├── db.py
│   │   └── models.py
│   └── utils/                  # Utilities
│       ├── logger.py
│       ├── confidence_calculator.py
│       └── mock_data.py
├── frontend/
│   └── index.html              # Single-page application
├── scripts/
│   ├── init_db.py              # Database initialization
│   ├── test_apis.py            # API key testing
│   └── test_system.py          # System testing
├── logs/                       # Log files (gitignored)
├── data/                       # Data files (gitignored)
│   └── chroma_db/              # Vector database
├── requirements.txt            # Python dependencies
├── docker-compose.yml          # Docker configuration
├── .env                        # Environment variables (gitignored)
└── README.md                   # Documentation
```

### Import Structure

**Backend imports use relative paths:**
- From `backend/` directory: `from database.models import ...`
- From `backend/` directory: `from services.orchestrator import ...`
- From `backend/` directory: `from agents.collection_agent import ...`

**Frontend:**
- No build step required
- Direct HTML file
- Inline JavaScript

---

## Dependencies

### Python Dependencies (`requirements.txt`)

**Core Framework:**
- `fastapi==0.104.1` - Web framework
- `uvicorn[standard]==0.24.0` - ASGI server
- `python-dotenv==1.0.0` - Environment variables

**Database:**
- `sqlalchemy==2.0.23` - ORM
- `alembic==1.12.1` - Migrations

**API Clients:**
- `anthropic==0.18.1` - Claude API
- `httpx==0.25.1` - Async HTTP client
- `requests==2.31.0` - HTTP library

**Data Processing:**
- `python-whois==0.8.0` - WHOIS lookups
- `praw==7.7.1` - Reddit API
- `tweepy==4.14.0` - Twitter API

**Vector Database (Optional):**
- `chromadb==0.4.18` - Vector DB
- `sentence-transformers==2.2.2` - Embeddings

**Utilities:**
- `pydantic==2.5.0` - Data validation
- `python-jose[cryptography]==3.3.0` - JWT
- `passlib[bcrypt]==1.7.4` - Password hashing
- `psutil==5.9.8` - System monitoring
- `python-multipart` - Form data (installed separately)

### Known Dependency Issues

**1. ChromaDB + NumPy 2.0**
- **Issue:** `np.float_` removed in NumPy 2.0
- **Status:** Made ChromaDB optional
- **Fix:** Wait for ChromaDB update or pin numpy<2.0

**2. PRAW Version**
- **Warning:** Version 7.7.1 is outdated (7.8.1 available)
- **Impact:** None (works fine)
- **Fix:** Update to latest version

---

## Configuration

### Environment Variables (`.env`)

**Required:**
```bash
ANTHROPIC_API_KEY=sk-ant-api03-...
DATABASE_URL=sqlite:///./osint.db
```

**Optional (with fallbacks):**
```bash
# Agent Orchestration
TINYFISH_API_KEY=
YUTORI_API_KEY=

# Authentication
AUTH0_DOMAIN=
AUTH0_CLIENT_ID=
AUTH0_CLIENT_SECRET=
JWT_SECRET=your-random-secret-key-min-32-chars
JWT_ALGORITHM=HS256

# Data Sources
REDDIT_CLIENT_ID=
REDDIT_CLIENT_SECRET=
REDDIT_USER_AGENT=OSINTInvestigation/1.0
TWITTER_API_KEY=
TWITTER_API_SECRET=
TWITTER_BEARER_TOKEN=
NEWS_API_KEY=

# Application
FRONTEND_URL=http://localhost:3000
BACKEND_URL=http://localhost:8000
ENVIRONMENT=development
```

### Configuration Files

**`docker-compose.yml`:**
- PostgreSQL service (optional)
- Redis service (optional)
- Profiles: "optional" (only start if needed)

**Logging Configuration:**
- Log directory: `logs/`
- Log file pattern: `osint_YYYYMMDD.log`
- Log level: INFO
- Format: Timestamp - Component - Level - Message

---

## Deployment

### Local Development

**Requirements:**
- Python 3.11+
- Virtual environment
- `.env` file with API keys

**Steps:**
1. `source venv/bin/activate`
2. `pip install -r requirements.txt`
3. `python scripts/init_db.py`
4. `cd backend && python -m uvicorn main:app --reload --port 8000`
5. Open `frontend/index.html` in browser

### Production Deployment

**Recommended Stack:**
- **Backend:** AWS Lambda + API Gateway (or Docker container)
- **Database:** PostgreSQL (RDS or managed)
- **Frontend:** S3 + CloudFront (or simple web server)
- **Logging:** CloudWatch or similar

**Docker Deployment:**
```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY backend/ ./backend/
COPY .env .
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Environment Variables:**
- Set all required API keys
- Use secrets management (AWS Secrets Manager, etc.)
- Set `ENVIRONMENT=production`
- Configure `DATABASE_URL` for PostgreSQL

---

## Code Quality & Best Practices

### Current State

**Good Practices:**
- ✅ Type hints in function signatures
- ✅ Docstrings for classes and methods
- ✅ Error handling with try/except
- ✅ Logging throughout
- ✅ Environment variable configuration
- ✅ Database session management

**Areas for Improvement:**
- ⚠️ No type checking (mypy)
- ⚠️ No code formatting (black)
- ⚠️ No linting (ruff/flake8)
- ⚠️ Some print() statements instead of logger
- ⚠️ No async context managers for resources
- ⚠️ No request/response models validation
- ⚠️ Hardcoded values (timeouts, limits)

### Recommended Improvements

**1. Add Type Checking**
```bash
pip install mypy
mypy backend/
```

**2. Add Code Formatting**
```bash
pip install black
black backend/
```

**3. Add Linting**
```bash
pip install ruff
ruff check backend/
```

**4. Replace Print Statements**
- Find all `print()` calls
- Replace with `logger.info()` or `logger.error()`

**5. Add Configuration Class**
```python
class Config:
    ANTHROPIC_MODEL = "claude-3-5-sonnet-20241022"
    INVESTIGATION_TIMEOUT = 60
    POLLING_INTERVAL = 2
    MAX_EVIDENCE_ITEMS = 100
```

---

## Performance Monitoring

### Current Monitoring

**Logging:**
- Request timing in middleware
- Agent execution logging
- Error logging with stack traces

**Status Endpoints:**
- `/health` - Quick health check
- `/status` - Detailed system metrics

### Recommended Monitoring

**Metrics to Track:**
1. Investigation completion time
2. Agent execution time (per agent)
3. API response times (per endpoint)
4. Error rates (per component)
5. Database query performance
6. Memory usage over time
7. Active investigations count

**Tools:**
- Add Prometheus metrics
- Add APM (Application Performance Monitoring)
- Add database query logging
- Add request tracing

---

## Future Enhancements

### Short Term (Next Sprint)

1. **Fix Known Bugs**
   - Vector DB compatibility
   - Database session management
   - Frontend polling on errors

2. **Add Testing**
   - Unit tests for utilities
   - Integration tests for API
   - End-to-end test suite

3. **Improve Error Handling**
   - Better error messages
   - Retry logic for API calls
   - Graceful degradation

### Medium Term

1. **Authentication**
   - JWT token implementation
   - User management
   - Role-based access control

2. **Performance**
   - Caching layer
   - Database query optimization
   - Connection pooling

3. **Features**
   - WebSocket support
   - Export reports (PDF, CSV)
   - Investigation templates

### Long Term

1. **Scalability**
   - Multi-server deployment
   - Message queue for agents
   - Distributed database

2. **Advanced Features**
   - Graph database for correlations
   - Machine learning for confidence
   - Custom agent creation

---

## API Rate Limits & Quotas

### Current Limits

**Anthropic Claude:**
- Model: claude-3-5-sonnet-20241022
- Rate limits: Varies by tier
- Current: Unknown (using Claude Pro)

**Reddit API:**
- Rate limit: 60 requests/minute
- Current: Not enforced in code

**Twitter/X API:**
- Rate limit: Varies by endpoint
- Current: `wait_on_rate_limit=False` (returns empty on limit)

**NewsAPI:**
- Free tier: 100 requests/day
- Current: Not enforced in code

### Recommendations

**Add Rate Limiting:**
1. Track API calls per source
2. Implement exponential backoff
3. Queue requests when rate limited
4. Cache responses when possible

---

## Data Privacy & Compliance

### Current State

**Data Storage:**
- All data stored locally (SQLite)
- No data encryption at rest
- No data retention policy

**Data Collection:**
- Collects publicly available information only
- No PII handling
- No data sharing

### Recommendations

**Privacy:**
1. Add data encryption
2. Implement data retention policies
3. Add user data deletion
4. Add privacy policy

**Compliance:**
1. GDPR compliance (if EU users)
2. Data export functionality
3. Audit logging
4. Consent management

---

## Troubleshooting Guide

### Common Issues

**1. Backend Won't Start**
- **Check:** Python version (3.11+)
- **Check:** Dependencies installed (`pip install -r requirements.txt`)
- **Check:** `.env` file exists and has `ANTHROPIC_API_KEY`
- **Check:** Port 8000 not in use (`lsof -ti:8000`)

**2. Database Errors**
- **Check:** Database file permissions
- **Check:** Run `python scripts/init_db.py`
- **Check:** SQLite version compatibility

**3. API Errors**
- **Check:** API keys in `.env`
- **Check:** Run `python scripts/test_apis.py`
- **Check:** Network connectivity
- **Check:** API rate limits

**4. Frontend Not Connecting**
- **Check:** Backend running on port 8000
- **Check:** CORS configuration
- **Check:** Browser console for errors
- **Check:** `API_BASE` in `frontend/index.html`

**5. Investigation Stuck**
- **Check:** Backend logs (`logs/osint_*.log`)
- **Check:** Investigation status via API
- **Check:** Agent states
- **Check:** Error messages in logs

### Debug Commands

```bash
# Check backend health
curl http://localhost:8000/health

# Check system status
curl http://localhost:8000/status

# Test investigation creation
curl -X POST http://localhost:8000/api/investigations \
  -H "Content-Type: application/json" \
  -d '{"target": {"type": "person", "value": "test"}, "focus_areas": ["social_media"]}'

# View logs
tail -f logs/osint_$(date +%Y%m%d).log

# Test API keys
python scripts/test_apis.py

# Run system tests
python scripts/test_system.py
```

---

## Code Review Checklist

### For Claude/AI Review

**Architecture:**
- [ ] Multi-agent orchestration is correct
- [ ] Parallel execution is properly implemented
- [ ] Error handling is comprehensive
- [ ] Database session management is correct

**Code Quality:**
- [ ] No hardcoded values
- [ ] All print() replaced with logger
- [ ] Type hints are accurate
- [ ] Docstrings are complete
- [ ] Error messages are helpful

**Security:**
- [ ] No API keys in code
- [ ] Input validation is present
- [ ] SQL injection prevention
- [ ] CORS is properly configured

**Performance:**
- [ ] No N+1 queries
- [ ] Async/await used correctly
- [ ] Database connections are pooled
- [ ] No memory leaks

**Testing:**
- [ ] Critical paths are tested
- [ ] Error cases are tested
- [ ] Edge cases are handled

---

## Appendix

### A. File Locations

**Backend:**
- Main app: `backend/main.py`
- Agents: `backend/agents/*.py`
- API: `backend/api/*.py`
- Services: `backend/services/*.py`
- Database: `backend/database/*.py`
- Utils: `backend/utils/*.py`

**Frontend:**
- UI: `frontend/index.html`

**Scripts:**
- DB init: `scripts/init_db.py`
- API test: `scripts/test_apis.py`
- System test: `scripts/test_system.py`

**Config:**
- Dependencies: `requirements.txt`
- Docker: `docker-compose.yml`
- Environment: `.env` (gitignored)

### B. Key Constants

**Timeouts:**
- Investigation target: 30-60 seconds
- API requests: 10 seconds (NewsAPI)
- Polling interval: 2 seconds

**Limits:**
- Evidence items per source: 5 (Reddit/Twitter), 4 (News)
- Analysis items: 10 (for Claude)
- Top findings: 5

**Confidence Thresholds:**
- High: >= 0.7
- Medium: >= 0.4
- Low: < 0.4

### C. API Response Times (Target)

- Health check: < 100ms
- Create investigation: < 500ms
- Get status: < 200ms
- Get evidence: < 300ms
- Submit feedback: < 500ms
- Get report: < 2000ms

---

**End of Technical Specification**

This document should be used for:
- Code review and improvements
- Bug identification and fixes
- Feature planning
- Architecture decisions
- Onboarding new developers
