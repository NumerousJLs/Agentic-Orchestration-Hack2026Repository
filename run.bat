@echo off
REM Multi-Agent OSINT Investigation - Startup Script (Windows)

echo Starting Multi-Agent OSINT Investigation System
echo.

REM Check if virtual environment is activated
if "%VIRTUAL_ENV%"=="" (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
)

REM Check if .env file exists
if not exist .env (
    echo .env file not found. Creating from .env.example...
    if exist .env.example (
        copy .env.example .env
        echo Created .env file. Please add your API keys!
    ) else (
        echo .env.example not found!
        exit /b 1
    )
)

REM Initialize database
echo Initializing database...
python scripts\init_db.py

REM Start backend
echo.
echo Starting backend server...
echo Backend will be available at http://localhost:8000
echo API docs at http://localhost:8000/docs
echo.
cd backend
python -m uvicorn main:app --reload --port 8000
