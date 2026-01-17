# How to Start the System

## Quick Start (2 Steps)

### Step 1: Start the Backend Server

Open a terminal and run:

```bash
cd /Users/study/Downloads/Projects/Hackathon/AgenticOrchestrationHackathon2026/Agentic-Orchestration-Hack2026Repository
source venv/bin/activate
cd backend
python -m uvicorn main:app --reload --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

**Keep this terminal open!** The server needs to keep running.

### Step 2: Open the Frontend

You have two options:

#### Option A: Open HTML file directly
1. Open `frontend/index.html` in your web browser
2. That's it! The frontend will connect to the backend automatically

#### Option B: Serve with HTTP server (recommended)
Open a **new terminal** and run:

```bash
cd /Users/study/Downloads/Projects/Hackathon/AgenticOrchestrationHackathon2026/Agentic-Orchestration-Hack2026Repository/frontend
python -m http.server 3000
```

Then open: http://localhost:3000 in your browser

---

## Verify Everything is Working

1. **Check Backend**: Open http://localhost:8000/health
   - Should show: `{"status":"healthy","orchestrator":"ready"}`

2. **Check API Docs**: Open http://localhost:8000/docs
   - Should show FastAPI interactive documentation

3. **Test Frontend**: 
   - Fill out the investigation form
   - Click "Start Investigation"
   - Watch the progress and evidence appear

---

## Troubleshooting

### Backend won't start?
- Make sure you're in the `backend/` directory
- Check that virtual environment is activated: `source venv/bin/activate`
- Verify `.env` file exists in project root

### Frontend can't connect?
- Make sure backend is running on port 8000
- Check browser console for errors (F12)
- Verify `API_BASE` in `frontend/index.html` is `http://localhost:8000/api`

### Port already in use?
- Kill the process: `lsof -ti:8000 | xargs kill` (Mac/Linux)
- Or change port in uvicorn command: `--port 8001`

---

## What You'll See

1. **Investigation Form**: Enter target type and value
2. **Progress Bar**: Shows agent progress (Collection → Correlation → Analysis → Validation)
3. **Evidence Cards**: Displays found evidence with confidence levels
4. **Feedback Controls**: Label confidence and trigger additional research

---

## Stopping the System

- **Backend**: Press `CTRL+C` in the backend terminal
- **Frontend Server**: Press `CTRL+C` in the frontend terminal (if using Option B)
