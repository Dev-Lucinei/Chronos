import requests
import json

BASE_URL = "http://localhost:8000"

def test_endpoint(name, url, method="GET", payload=None):
    print(f"Testing {name} ({url})...")
    try:
        if method == "GET":
            response = requests.get(url)
        else:
            response = requests.post(url, json=payload)
        
        print(f"Status: {response.status_code}")
        try:
            print(f"Response: {json.dumps(response.json(), indent=2)[:500]}...") # Truncate
        except:
            print(f"Response (text): {response.text[:200]}")
            
        if response.status_code == 200:
            print("✅ Success")
        else:
            print("❌ Failed")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    print("-" * 40)

def main():
    # 1. Health
    test_endpoint("Health", f"{BASE_URL}/api/health")
    
    # 2. File System List (Root)
    test_endpoint("FS List Root", f"{BASE_URL}/api/fs/list")
    
    # 3. File System List (src)
    test_endpoint("FS List src", f"{BASE_URL}/api/fs/list?path=src")
    
    # 4. Search
    test_endpoint("Search", f"{BASE_URL}/api/search?q=FastAPI")
    
    # 5. Chat (Simulated)
    # Assuming chat endpoint is /api/tools/chat or similar - need to verify route
    # Based on main.py: app.include_router(tools.router)
    # Let's check tools.py or just try a common path
    
if __name__ == "__main__":
    main()
