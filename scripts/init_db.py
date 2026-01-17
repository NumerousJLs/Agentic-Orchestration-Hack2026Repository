"""
Initialize database schema
"""
import sys
import os

# Add backend directory to path
backend_path = os.path.join(os.path.dirname(__file__), '..', 'backend')
sys.path.insert(0, backend_path)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

# Change to backend directory for imports
os.chdir(backend_path)

from database.db import init_db, engine, Base
from database.models import Investigation, EvidenceItem, UserFeedback

def main():
    """Initialize database"""
    print("Initializing database...")
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    print("✅ Database initialized successfully!")
    print(f"Database location: {engine.url}")

if __name__ == "__main__":
    main()
