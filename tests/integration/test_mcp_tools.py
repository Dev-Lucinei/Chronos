import requests
import json
import time

BASE_URL = "http://localhost:8000/api/mcp"


def test_tool(tool_name, params, description):
    print(f"\n--- Testing {description} ({tool_name}) ---")
    url = f"{BASE_URL}/execute"
    payload = {
        "tool_name": tool_name,
        "parameters": params,
        "context": {
            "workspace_root": "c:/Users/lucin/Downloads/6. Scripts/K@-75",
            "current_file": "src/backend/main.py",
        },
    }

    start = time.time()
    try:
        print(f"Sending request to {url}...")
        response = requests.post(url, json=payload, timeout=60)
        duration = time.time() - start

        print(f"Duration: {duration:.2f}s")
        print(f"Status: {response.status_code}")

        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                print("✅ SUCCESS")
                result = data.get("result", "")
                print(
                    f"Result preview: {result[:200]}..."
                    if len(str(result)) > 200
                    else f"Result: {result}"
                )
            else:
                print(f"❌ FAILED (API Error): {data.get('error')}")
        else:
            print(f"❌ FAILED (HTTP {response.status_code}): {response.text}")

    except Exception as e:
        print(f"❌ FAILED (Exception): {str(e)}")


# 1. Test List Tools
print("\n--- Testing List Tools ---")
try:
    resp = requests.get(f"{BASE_URL}/tools")
    if resp.status_code == 200:
        tools = resp.json().get("tools", [])
        print(f"✅ SUCCESS: Found {len(tools)} tools")
        print(f"Tools: {', '.join([t['name'] for t in tools])}")
    else:
        print(f"❌ FAILED: {resp.status_code}")
except Exception as e:
    print(f"❌ FAILED: {e}")

# 2. Test Quality Tool (Local, Fast)
test_tool("quality_tool", {"path": "src/backend/api"}, "Quality Analysis (Local)")

# 3. Test Explain Code (AI, Slower)
test_tool("explain_code", {"code": "def hello(): return 'world'"}, "Explain Code (AI)")
