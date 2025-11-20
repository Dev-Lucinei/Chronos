import requests

BASE_URL = "http://localhost:8000"

# Test different variations
endpoints = [
    "/api/search?q=FastAPI",
    "/api/search/?q=FastAPI",
    "/search?q=FastAPI",
    "/search/?q=FastAPI",
]

print("Testing search endpoint variations...")
print("=" * 60)

for endpoint in endpoints:
    url = BASE_URL + endpoint
    print(f"\nTesting: {url}")
    try:
        response = requests.get(url)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Success - Found {len(data)} results")
        else:
            print(f"❌ Failed - {response.json()}")
    except Exception as e:
        print(f"❌ Error: {e}")

print("\n" + "=" * 60)
print("\nTesting API docs...")
docs_url = f"{BASE_URL}/docs"
print(f"API Docs: {docs_url}")
print("Open this in a browser to see all registered routes")
