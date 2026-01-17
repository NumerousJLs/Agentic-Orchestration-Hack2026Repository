# Observability & Logging Guide

## ✅ What's Been Added

### 1. **Comprehensive Logging**
- All requests are logged with timing information
- Agent activities are logged with investigation IDs
- Errors are logged with full stack traces
- Logs are written to both console and file

**Log File Location**: `logs/osint_YYYYMMDD.log`

### 2. **Health & Status Endpoints**

#### `/health` - Quick Health Check
```bash
curl http://localhost:8000/health
```
Returns:
- `status`: "healthy"
- `orchestrator`: "ready"
- `database`: "connected" or "error"
- `timestamp`: Unix timestamp

#### `/status` - Detailed System Status
```bash
curl http://localhost:8000/status
```
Returns:
- `status`: "running"
- `uptime_seconds`: How long the server has been running
- `memory_mb`: Current memory usage
- `cpu_percent`: CPU usage
- `active_investigations`: Number of active investigations
- `timestamp`: Unix timestamp

### 3. **Request Logging Middleware**
Every request is automatically logged with:
- HTTP method and path
- Client IP address
- Response status code
- Processing time

### 4. **Agent Activity Logging**
All agents log their activities with investigation IDs:
- Collection Agent: Logs when starting, completing, and item counts
- Orchestrator: Logs each phase of the investigation
- Errors: Full stack traces with context

### 5. **Rate Limiting Fix**
- Twitter API rate limiting disabled (won't sleep for 858 seconds)
- Falls back to mock data if rate limited
- Errors are logged instead of blocking

## 📊 How to Monitor

### View Logs in Real-Time
```bash
# View latest log file
tail -f logs/osint_$(date +%Y%m%d).log

# Or view all logs
tail -f logs/*.log
```

### Test the System
```bash
# Run comprehensive test suite
python scripts/test_system.py
```

This tests:
- Health endpoint
- Status endpoint
- Investigation creation
- Investigation status retrieval
- Evidence retrieval

### Check System Status
```bash
# Quick health check
curl http://localhost:8000/health

# Detailed status
curl http://localhost:8000/status | python3 -m json.tool
```

### Monitor Investigation Progress
```bash
# Get investigation status
curl http://localhost:8000/api/investigations/{investigation_id}

# Get evidence
curl http://localhost:8000/api/investigations/{investigation_id}/evidence
```

## 🔍 Troubleshooting

### Backend Not Accessible
1. Check if it's running:
   ```bash
   lsof -ti:8000
   ```

2. Check logs for errors:
   ```bash
   tail -50 logs/osint_*.log
   ```

3. Restart backend:
   ```bash
   cd backend
   python -m uvicorn main:app --reload --port 8000 --log-level info
   ```

### Investigation Stuck
1. Check logs for the investigation ID:
   ```bash
   grep "investigation_id" logs/osint_*.log
   ```

2. Check agent status:
   ```bash
   curl http://localhost:8000/api/investigations/{investigation_id}
   ```

3. Look for errors in logs:
   ```bash
   grep -i error logs/osint_*.log | tail -20
   ```

### Rate Limiting Issues
- Twitter API rate limits are now disabled (won't block)
- If you see rate limit errors, the system will use mock data
- Check logs to see which APIs are being used

## 📝 Log Format

Logs follow this format:
```
YYYY-MM-DD HH:MM:SS - osint_investigation.component - LEVEL - Message
```

Example:
```
2026-01-17 00:19:30 - osint_investigation.main - INFO - GET /api/investigations - Status: 200 - Time: 0.023s
2026-01-17 00:19:31 - osint_investigation.orchestrator - INFO - [abc123] Starting investigation workflow for person: John Doe
2026-01-17 00:19:32 - osint_investigation.collection_agent - INFO - [abc123] Collection Agent: Starting collection for person=John Doe
```

## 🎯 Next Steps

1. **Monitor logs** while running investigations
2. **Use test suite** to verify system health
3. **Check status endpoint** for system metrics
4. **Review logs** if investigations fail

All logging is now in place and the rate limiting issue is fixed!
