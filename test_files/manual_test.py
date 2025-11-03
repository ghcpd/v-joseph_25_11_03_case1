"""
Manual Testing Examples for Flask Async Task API

This file provides examples for manually testing the API using curl or Python.
"""

import requests
import time
import json

BASE_URL = "http://localhost:5000"


def test_ping():
    """Test health check endpoint"""
    print("\n=== Testing /ping ===")
    response = requests.get(f"{BASE_URL}/ping")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.json()


def test_add(x, y):
    """Test addition endpoint"""
    print(f"\n=== Testing /add with x={x}, y={y} ===")
    response = requests.post(
        f"{BASE_URL}/add",
        json={"x": x, "y": y},
        headers={"Content-Type": "application/json"}
    )
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Task ID: {data.get('task_id')}")
    
    # Get result
    task_id = data["task_id"]
    result = wait_for_result(task_id)
    print(f"Result: {result}")
    return result


def test_multiply(numbers):
    """Test multiplication endpoint"""
    print(f"\n=== Testing /multiply with numbers={numbers} ===")
    response = requests.post(
        f"{BASE_URL}/multiply",
        json={"numbers": numbers},
        headers={"Content-Type": "application/json"}
    )
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Task ID: {data.get('task_id')}")
    
    # Get result
    task_id = data["task_id"]
    result = wait_for_result(task_id)
    print(f"Result: {result}")
    return result


def test_upload(filepath):
    """Test file upload endpoint"""
    print(f"\n=== Testing /upload with file={filepath} ===")
    with open(filepath, 'rb') as f:
        files = {'file': (filepath, f)}
        response = requests.post(f"{BASE_URL}/upload", files=files)
    
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Task ID: {data.get('task_id')}")
    
    # Get result
    task_id = data["task_id"]
    result = wait_for_result(task_id)
    print(f"Result: {result}")
    return result


def wait_for_result(task_id, max_wait=10):
    """Poll for task result"""
    print(f"Waiting for task {task_id} to complete...")
    start_time = time.time()
    
    while time.time() - start_time < max_wait:
        response = requests.get(f"{BASE_URL}/result/{task_id}")
        data = response.json()
        status = data.get("status")
        
        print(f"  Status: {status}", end="\r")
        
        if status == "SUCCESS":
            print()  # New line
            return data
        elif status == "FAILURE":
            print()
            print(f"Task failed: {data.get('result')}")
            return data
        
        time.sleep(0.5)
    
    print()
    print(f"Task did not complete within {max_wait} seconds")
    return {"status": "TIMEOUT"}


def run_all_tests():
    """Run all test examples"""
    print("=" * 60)
    print("Flask Async Task API - Manual Testing")
    print("=" * 60)
    
    try:
        # Test ping
        test_ping()
        
        # Test addition
        test_add(10, 5)
        test_add(100, 200)
        test_add(-5, 3)
        
        # Test multiplication
        test_multiply([2, 3, 4])
        test_multiply([5, 10])
        test_multiply([7])
        
        # Test file upload (if sample.txt exists)
        try:
            test_upload("sample.txt")
        except FileNotFoundError:
            print("\n=== Skipping file upload test (sample.txt not found) ===")
        
        print("\n" + "=" * 60)
        print("All tests completed!")
        print("=" * 60)
        
    except requests.exceptions.ConnectionError:
        print("\nError: Cannot connect to API at http://localhost:5000")
        print("Make sure:")
        print("  1. Redis is running: redis-server")
        print("  2. Celery worker is running: celery -A tasks worker --loglevel=info")
        print("  3. Flask app is running: python app.py")


if __name__ == "__main__":
    run_all_tests()
