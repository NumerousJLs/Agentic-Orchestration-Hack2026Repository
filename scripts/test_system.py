"""
System testing script
"""
import requests
import json
import time
import sys

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("Testing /health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        print(f"✅ Health check: {response.status_code}")
        print(f"   Response: {json.dumps(response.json(), indent=2)}")
        return True
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_status():
    """Test status endpoint"""
    print("\nTesting /status endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/status", timeout=5)
        print(f"✅ Status check: {response.status_code}")
        print(f"   Response: {json.dumps(response.json(), indent=2)}")
        return True
    except Exception as e:
        print(f"❌ Status check failed: {e}")
        return False

def test_create_investigation():
    """Test creating an investigation"""
    print("\nTesting POST /api/investigations...")
    try:
        payload = {
            "target": {"type": "person", "value": "test_user"},
            "focus_areas": ["social_media", "news"]
        }
        response = requests.post(
            f"{BASE_URL}/api/investigations",
            json=payload,
            timeout=10
        )
        print(f"✅ Create investigation: {response.status_code}")
        data = response.json()
        print(f"   Investigation ID: {data.get('investigation_id')}")
        print(f"   Status: {data.get('status')}")
        return data.get('investigation_id')
    except Exception as e:
        print(f"❌ Create investigation failed: {e}")
        return None

def test_get_investigation(investigation_id):
    """Test getting investigation status"""
    if not investigation_id:
        return
    print(f"\nTesting GET /api/investigations/{investigation_id}...")
    try:
        response = requests.get(
            f"{BASE_URL}/api/investigations/{investigation_id}",
            timeout=5
        )
        print(f"✅ Get investigation: {response.status_code}")
        data = response.json()
        print(f"   Status: {data.get('status')}")
        print(f"   Progress: {json.dumps(data.get('progress', {}), indent=4)}")
        return True
    except Exception as e:
        print(f"❌ Get investigation failed: {e}")
        return False

def test_get_evidence(investigation_id):
    """Test getting evidence"""
    if not investigation_id:
        return
    print(f"\nTesting GET /api/investigations/{investigation_id}/evidence...")
    try:
        response = requests.get(
            f"{BASE_URL}/api/investigations/{investigation_id}/evidence",
            timeout=5
        )
        print(f"✅ Get evidence: {response.status_code}")
        data = response.json()
        print(f"   Total items: {data.get('total_count', 0)}")
        print(f"   High confidence: {data.get('high_confidence_count', 0)}")
        return True
    except Exception as e:
        print(f"❌ Get evidence failed: {e}")
        return False

def main():
    print("=" * 60)
    print("OSINT Investigation System - Test Suite")
    print("=" * 60)
    
    # Test basic endpoints
    if not test_health():
        print("\n❌ Backend is not running or not accessible!")
        print("   Start it with: cd backend && python -m uvicorn main:app --reload --port 8000")
        sys.exit(1)
    
    test_status()
    
    # Test investigation flow
    investigation_id = test_create_investigation()
    
    if investigation_id:
        # Wait a bit for agents to start
        print("\n⏳ Waiting 5 seconds for agents to start...")
        time.sleep(5)
        
        # Check status
        test_get_investigation(investigation_id)
        
        # Check evidence
        test_get_evidence(investigation_id)
    
    print("\n" + "=" * 60)
    print("Test suite completed!")
    print("=" * 60)

if __name__ == "__main__":
    main()
