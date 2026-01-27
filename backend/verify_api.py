import requests
import sys

BASE_URL = "http://127.0.0.1:8002"

def test_root():
    print("Testing Root Endpoint...")
    try:
        r = requests.get(f"{BASE_URL}/")
        r.raise_for_status()
        print(f"Success: {r.json()}")
    except Exception as e:
        print(f"Failed: {e}")
        sys.exit(1)

def test_create_job():
    print("\nTesting Create Job...")
    try:
        payload = {"url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"}
        r = requests.post(f"{BASE_URL}/api/jobs", json=payload)
        r.raise_for_status()
        data = r.json()
        print(f"Success: {data}")
        return data["id"]
    except Exception as e:
        print(f"Failed: {e}")
        if 'r' in locals():
            print(f"Response: {r.text}")
        sys.exit(1)

def test_get_job(job_id):
    print(f"\nTesting Get Job {job_id}...")
    try:
        r = requests.get(f"{BASE_URL}/api/jobs/{job_id}")
        r.raise_for_status()
        print(f"Success: {r.json()}")
    except Exception as e:
        print(f"Failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    test_root()
    job_id = test_create_job()
    test_get_job(job_id)
    print("\nAll tests passed!")
