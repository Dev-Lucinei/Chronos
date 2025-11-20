import requests
import json
import time

url = "http://localhost:8000/api/mcp/execute"
payload = {
    "tool_name": "chat",
    "parameters": {
        "message": "Hello"
    },
    "context": {
        "current_file": None,
        "selected_code": None
    }
}

print(f"Sending request to {url}...")
start = time.time()
try:
    response = requests.post(url, json=payload, timeout=30)
    duration = time.time() - start
    print(f"Duration: {duration:.2f}s")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")
