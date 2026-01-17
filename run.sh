#!/bin/bash

# Multi-Agent OSINT Investigation - Startup Script

echo "🚀 Starting Multi-Agent OSINT Investigation System"
echo ""

# Check if virtual environment is activated
if [ -z "$VIRTUAL_ENV" ]; then
    echo "⚠️  Virtual environment not activated. Activating..."
    source venv/bin/activate
fi

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from .env.example..."
    if [ -f .env.example ]; then
        cp .env.example .env
        echo "✅ Created .env file. Please add your API keys!"
    else
        echo "❌ .env.example not found!"
        exit 1
    fi
fi

# Initialize database
echo "📊 Initializing database..."
python scripts/init_db.py

# Start backend
echo ""
echo "🔧 Starting backend server..."
echo "   Backend will be available at http://localhost:8000"
echo "   API docs at http://localhost:8000/docs"
echo ""
cd backend
python -m uvicorn main:app --reload --port 8000
