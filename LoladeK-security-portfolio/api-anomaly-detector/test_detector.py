import requests
import time

BASE_URL = "http://localhost:8000"

print("=" * 50)
print("AI Agent Simulation Test")
print("=" * 50)

print("\n[1] Simulating AGENT traffic (fast, precise, wide coverage)...")
for i in range(20):
    url = f"{BASE_URL}/api/v1/endpoint{i}"
    try:
        resp = requests.get(url)
        print(f"  Request {i+1:02d}: GET /api/v1/endpoint{i} -> {resp.status_code}")
    except Exception as e:
        print(f"  Request {i+1:02d}: FAILED -> {e}")
        print("  Is the server running? Start it with: uvicorn main:app --reload")
        break
    time.sleep(0.02)  # 20ms gaps — agent-like, CV will be very low

print("\n[2] Simulating HUMAN traffic (slow, random, focused)...")
human_paths = ["/", "/dashboard", "/dashboard", "/profile", "/dashboard"]
for i, path in enumerate(human_paths):
    try:
        resp = requests.get(f"{BASE_URL}{path}")
        print(f"  Request {i+1}: GET {path} -> {resp.status_code}")
    except Exception as e:
        print(f"  Request {i+1}: FAILED -> {e}")
        break
    time.sleep(2.5)  # 2.5 second gaps — human pace

print("\n[3] Checking traffic.log...")
try:
    with open("traffic.log") as f:
        lines = f.readlines()
    print(f"  {len(lines)} requests logged")
    print(f"  Last entry: {lines[-1][:80]}..." if lines else "  No entries yet")
except FileNotFoundError:
    print("  traffic.log not found — requests may not be hitting the server")

print("\nDone. If agent detected, check Slack for the alert.")