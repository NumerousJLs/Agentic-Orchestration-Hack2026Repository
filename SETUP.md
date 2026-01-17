# Setup Guide - Multi-Agent OSINT Investigation

## Quick Start (5 minutes)

1. **Activate virtual environment**
   ```bash
   source venv/bin/activate  # Mac/Linux
   # or
   venv\Scripts\activate  # Windows
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env and add your ANTHROPIC_API_KEY (required)
   ```

4. **Initialize database**
   ```bash
   python scripts/init_db.py
   ```

5. **Start backend**
   ```bash
   cd backend
   python -m uvicorn main:app --reload --port 8000
   ```

6. **Open frontend**
   - Open `frontend/index.html` in your browser
   - Or serve it: `cd frontend && python -m http.server 3000`

## Required API Keys

### Critical (Must Have)
- **Anthropic API Key**: https://console.anthropic.com/
  - Go to API Keys section
  - Create new key
  - Copy to `.env` as `ANTHROPIC_API_KEY`

### Optional (Will use mock data if not available)
- **TinyFish API**: Contact hackathon organizers
- **Yutori API**: Contact hackathon organizers  
- **Reddit API**: https://www.reddit.com/prefs/apps (create script app)
- **Twitter/X API**: https://developer.twitter.com/ (apply for access)
- **NewsAPI**: https://newsapi.org/ (free tier available)

## Testing API Keys

```bash
python scripts/test_apis.py
```

This will test all configured API keys and show which ones are working.

## Project Structure

```
.
├── backend/              # FastAPI backend
│   ├── main.py          # Application entry point
│   ├── agents/          # Agent implementations
│   ├── api/             # API endpoints
│   ├── services/        # Service layer
│   ├── database/        # Database models
│   └── utils/           # Utilities
├── frontend/            # HTML frontend
├── scripts/              # Setup scripts
└── requirements.txt     # Python dependencies
```

## API Endpoints

- `POST /api/investigations` - Start investigation
- `GET /api/investigations/{id}` - Get status
- `GET /api/investigations/{id}/evidence` - Get evidence
- `POST /api/investigations/{id}/evidence/{evidence_id}/feedback` - Submit feedback
- `GET /api/investigations/{id}/report` - Get report

## Troubleshooting

### Database errors
- Make sure SQLite is available (comes with Python)
- Run `python scripts/init_db.py` again

### Import errors
- Make sure you're running from the `backend/` directory
- Or use: `cd backend && python -m uvicorn main:app --reload`

### API key errors
- Check `.env` file exists and has correct keys
- Run `python scripts/test_apis.py` to verify

### Frontend not connecting
- Make sure backend is running on port 8000
- Check browser console for CORS errors
- Update `API_BASE` in `frontend/index.html` if needed

## Demo Flow

1. User submits investigation (target type + value)
2. Collection Agent gathers data (5-20s)
3. Correlation + Analysis run in parallel (20-35s)
4. Validation calculates confidence (35-45s)
5. Results displayed (45-60s total)
6. User can provide feedback and trigger additional research

## Performance

- **Target**: 30-60 seconds total
- **Optimizations**: Parallel agent execution, limited data sources for demo, mock data fallback
