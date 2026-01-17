"""
Main FastAPI application entry point for OSINT Investigation System
"""
from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
from contextlib import asynccontextmanager
import os
import time
from pathlib import Path
from dotenv import load_dotenv
import logging

# Load environment variables from project root
env_path = Path(__file__).parent.parent / '.env'
load_dotenv(dotenv_path=env_path)

# Setup logging
from utils.logger import get_logger
logger = get_logger("main")

from database.db import init_db, get_db
from api import investigations, evidence, feedback, reports
from services.orchestrator import LocalOrchestrator

# Initialize orchestrator
orchestrator = LocalOrchestrator()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database on startup"""
    logger.info("Starting OSINT Investigation System...")
    try:
        init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Database initialization failed: {e}", exc_info=True)
    yield
    logger.info("Shutting down OSINT Investigation System...")


app = FastAPI(
    title="Multi-Agent OSINT Investigation API",
    description="Orchestrated multi-agent system for OSINT investigations with user feedback",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        os.getenv("FRONTEND_URL", "http://localhost:3000"),
        "http://localhost:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:3001",
        "http://localhost:8080",
        "http://127.0.0.1:8080",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(investigations.router, prefix="/api/investigations", tags=["investigations"])
app.include_router(evidence.router, prefix="/api/investigations", tags=["evidence"])
app.include_router(feedback.router, prefix="/api/investigations", tags=["feedback"])
app.include_router(reports.router, prefix="/api/investigations", tags=["reports"])


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all requests"""
    start_time = time.time()
    logger.info(f"{request.method} {request.url.path} - Client: {request.client.host if request.client else 'unknown'}")
    
    try:
        response = await call_next(request)
        process_time = time.time() - start_time
        logger.info(f"{request.method} {request.url.path} - Status: {response.status_code} - Time: {process_time:.3f}s")
        return response
    except Exception as e:
        process_time = time.time() - start_time
        logger.error(f"{request.method} {request.url.path} - Error: {e} - Time: {process_time:.3f}s", exc_info=True)
        raise


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Multi-Agent OSINT Investigation API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
        "status": "/status"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        from database.db import engine
        from sqlalchemy import text
        # Quick DB check
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        db_status = "connected"
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        db_status = "error"
    
    return {
        "status": "healthy",
        "orchestrator": "ready",
        "database": db_status,
        "timestamp": time.time()
    }


@app.get("/status")
async def system_status():
    """Detailed system status endpoint"""
    import psutil
    import os
    
    process = psutil.Process(os.getpid())
    
    return {
        "status": "running",
        "uptime_seconds": time.time() - process.create_time(),
        "memory_mb": process.memory_info().rss / 1024 / 1024,
        "cpu_percent": process.cpu_percent(interval=0.1),
        "active_investigations": 0,  # TODO: Track this
        "timestamp": time.time()
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
