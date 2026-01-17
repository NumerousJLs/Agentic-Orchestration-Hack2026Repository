# AgentOSINT

**Intelligence at the Speed of Thought**

An AI-powered OSINT investigation platform that orchestrates specialized agents to gather, analyze, and verify intelligence in under 60 seconds, with human-in-the-loop feedback for accuracy.

## Features

- **Multi-Agent Orchestration**: 5 specialized agents (Collection, Correlation, Analysis, Validation, Reporting) working in parallel
- **User Feedback Loop**: Users can label evidence confidence (High/Medium/Low) and trigger additional research
- **Fast Performance**: Complete investigations in 30-60 seconds
- **Real-Time Updates**: Live progress tracking and evidence display
- **Transparent Provenance**: Every finding shows source, timestamp, and confidence

## Quick Start

### Prerequisites

- Python 3.11+
- (Optional) Docker Desktop for PostgreSQL/Redis

### Setup

1. **Clone and navigate to project**
   ```bash
   cd Agentic-Orchestration-Hack2026Repository
   ```

2. **Activate virtual environment**
   ```bash
   source venv/bin/activate  # or `venv\Scripts\activate` on Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env and add your API keys
   ```

5. **Initialize database**
   ```bash
   python scripts/init_db.py
   ```

6. **Test API keys** (optional)
   ```bash
   python scripts/test_apis.py
   ```

7. **Start backend**
   ```bash
   cd backend
   python -m uvicorn main:app --reload --port 8000
   ```

8. **Open frontend**
   - Open `frontend/index.html` in your browser
   - Or serve it with a simple HTTP server:
     ```bash
     cd frontend
     python -m http.server 3000
     ```

## Required API Keys

### Critical (Required)
- **Anthropic API Key**: Get from https://console.anthropic.com/

### Optional (Will use mock data if not available)
- **TinyFish API**: Contact hackathon organizers
- **Yutori API**: Contact hackathon organizers
- **Reddit API**: Create app at https://www.reddit.com/prefs/apps
- **Twitter/X API**: Apply at https://developer.twitter.com/
- **NewsAPI**: Get from https://newsapi.org/

## Project Structure

```
.
├── backend/
│   ├── main.py                 # FastAPI application
│   ├── agents/                  # Agent implementations
│   │   ├── collection_agent.py
│   │   ├── correlation_agent.py
│   │   ├── analysis_agent.py
│   │   ├── validation_agent.py
│   │   └── reporting_agent.py
│   ├── api/                     # API endpoints
│   │   ├── investigations.py
│   │   ├── evidence.py
│   │   ├── feedback.py
│   │   └── reports.py
│   ├── services/                # Service layer
│   │   ├── orchestrator.py
│   │   ├── anthropic_client.py
│   │   ├── data_sources.py
│   │   └── vector_db.py
│   ├── database/                # Database models
│   │   ├── db.py
│   │   └── models.py
│   └── utils/                   # Utilities
│       ├── confidence_calculator.py
│       └── mock_data.py
├── frontend/
│   └── index.html               # Simple HTML frontend
├── scripts/
│   ├── init_db.py              # Database initialization
│   └── test_apis.py            # API key testing
├── requirements.txt
├── docker-compose.yml
└── README.md
```

## API Endpoints

- `POST /api/investigations` - Start new investigation
- `GET /api/investigations/{id}` - Get investigation status
- `GET /api/investigations/{id}/evidence` - Get evidence items
- `POST /api/investigations/{id}/evidence/{evidence_id}/feedback` - Submit user feedback
- `GET /api/investigations/{id}/report` - Get investigation report

## How It Works

1. **User submits investigation** → Backend creates investigation record
2. **Collection Agent** → Gathers data from multiple sources (parallel)
3. **Correlation Agent** → Finds connections between evidence (uses Claude for entity extraction)
4. **Analysis Agent** → Analyzes patterns and generates insights (uses Claude)
5. **Validation Agent** → Calculates confidence scores
6. **User Feedback** → User labels confidence, can trigger additional research
7. **Reporting Agent** → Generates comprehensive report (uses Claude)

## Demo Flow (30-60 seconds)

- 0-5s: Investigation starts, agents initialize
- 5-20s: Collection Agent gathers data
- 20-35s: Correlation + Analysis run in parallel
- 35-45s: Validation calculates confidence
- 45-60s: Results displayed, user can interact

## Environment Variables

See `.env.example` for all available configuration options.

Minimum required:
- `ANTHROPIC_API_KEY` - For AI reasoning

## License

MIT License
