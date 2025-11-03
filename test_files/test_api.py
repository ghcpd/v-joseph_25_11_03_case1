"""
Test Suite for Flask Async Task API

This test suite verifies the functionality of all API endpoints
and task processing capabilities.

Prerequisites:
- Redis server must be running
- Celery worker must be running
- Flask app must be running

Run with: pytest test_api.py -v
"""

import pytest
import requests
import time
import json
import os
from pathlib import Path

# Configuration
BASE_URL = "http://localhost:5000"
TIMEOUT = 10  # Maximum seconds to wait for task completion


class TestAPI:
    """Test class for Flask API endpoints"""

    @classmethod
    def setup_class(cls):
        """Setup before running any tests"""
        # Verify API is reachable
        try:
            response = requests.get(f"{BASE_URL}/ping", timeout=5)
            assert response.status_code == 200, "API is not reachable. Make sure Flask app is running."
        except requests.exceptions.ConnectionError:
            pytest.fail("Cannot connect to API. Make sure Flask app is running on port 5000.")

    def wait_for_task(self, task_id, timeout=TIMEOUT):
        """
        Poll for task completion
        
        Args:
            task_id: The Celery task ID
            timeout: Maximum seconds to wait
            
        Returns:
            dict: Final task result
        """
        start_time = time.time()
        while time.time() - start_time < timeout:
            response = requests.get(f"{BASE_URL}/result/{task_id}")
            assert response.status_code == 200, f"Failed to get result for task {task_id}"
            
            result = response.json()
            status = result.get("status")
            
            if status == "SUCCESS":
                return result
            elif status == "FAILURE":
                pytest.fail(f"Task {task_id} failed: {result.get('result')}")
            
            time.sleep(0.5)  # Wait before polling again
        
        pytest.fail(f"Task {task_id} did not complete within {timeout} seconds")

    def test_ping_endpoint(self):
        """Test the /ping health check endpoint"""
        response = requests.get(f"{BASE_URL}/ping")
        
        assert response.status_code == 200
        data = response.json()
        assert data.get("status") == "ok"

    def test_add_endpoint(self):
        """Test the /add endpoint for addition task"""
        payload = {"x": 10, "y": 5}
        response = requests.post(
            f"{BASE_URL}/add",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        # Verify task was queued
        assert response.status_code == 202
        data = response.json()
        assert "task_id" in data
        
        task_id = data["task_id"]
        
        # Wait for task to complete and verify result
        result = self.wait_for_task(task_id)
        assert result["status"] == "SUCCESS"
        assert result["result"] == 15  # 10 + 5 = 15

    def test_add_negative_numbers(self):
        """Test addition with negative numbers"""
        payload = {"x": -5, "y": 3}
        response = requests.post(f"{BASE_URL}/add", json=payload)
        
        assert response.status_code == 202
        task_id = response.json()["task_id"]
        
        result = self.wait_for_task(task_id)
        assert result["result"] == -2  # -5 + 3 = -2

    def test_multiply_endpoint(self):
        """Test the /multiply endpoint for multiplication task"""
        payload = {"numbers": [2, 3, 4]}
        response = requests.post(
            f"{BASE_URL}/multiply",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        assert response.status_code == 202
        data = response.json()
        assert "task_id" in data
        
        task_id = data["task_id"]
        
        # Wait for task to complete and verify result
        result = self.wait_for_task(task_id)
        assert result["status"] == "SUCCESS"
        assert result["result"] == 24  # 2 * 3 * 4 = 24

    def test_multiply_empty_array(self):
        """Test multiplication with empty array"""
        payload = {"numbers": []}
        response = requests.post(f"{BASE_URL}/multiply", json=payload)
        
        assert response.status_code == 202
        task_id = response.json()["task_id"]
        
        result = self.wait_for_task(task_id)
        assert result["result"] == 1  # Empty product = 1

    def test_multiply_single_number(self):
        """Test multiplication with single number"""
        payload = {"numbers": [42]}
        response = requests.post(f"{BASE_URL}/multiply", json=payload)
        
        assert response.status_code == 202
        task_id = response.json()["task_id"]
        
        result = self.wait_for_task(task_id)
        assert result["result"] == 42

    def test_upload_endpoint(self):
        """Test the /upload endpoint for file processing"""
        # Create a temporary test file
        test_content = "Hello world this is a test file with multiple words"
        test_filename = "test_upload.txt"
        
        # Write test file
        with open(test_filename, "w") as f:
            f.write(test_content)
        
        try:
            # Upload the file
            with open(test_filename, "rb") as f:
                files = {"file": (test_filename, f)}
                response = requests.post(f"{BASE_URL}/upload", files=files)
            
            assert response.status_code == 202
            data = response.json()
            assert "task_id" in data
            
            task_id = data["task_id"]
            
            # Wait for task to complete and verify result
            result = self.wait_for_task(task_id)
            assert result["status"] == "SUCCESS"
            
            task_result = result["result"]
            assert task_result["file"] == test_filename
            assert task_result["words"] == 10  # Word count of test content
            
        finally:
            # Cleanup test file
            if os.path.exists(test_filename):
                os.remove(test_filename)
            
            # Cleanup uploaded file
            uploaded_file = os.path.join("uploads", test_filename)
            if os.path.exists(uploaded_file):
                os.remove(uploaded_file)

    def test_result_endpoint_invalid_task(self):
        """Test /result endpoint with invalid task ID"""
        fake_task_id = "00000000-0000-0000-0000-000000000000"
        response = requests.get(f"{BASE_URL}/result/{fake_task_id}")
        
        assert response.status_code == 200
        data = response.json()
        # Invalid task IDs should return PENDING status
        assert data["status"] == "PENDING"

    def test_add_missing_parameters(self):
        """Test /add endpoint with missing parameters"""
        payload = {"x": 10}  # Missing 'y'
        response = requests.post(f"{BASE_URL}/add", json=payload)
        
        # Task should be queued even with None values
        assert response.status_code == 202
        # Note: The actual task will likely fail or handle None values

    def test_concurrent_tasks(self):
        """Test submitting multiple tasks concurrently"""
        task_ids = []
        
        # Submit 5 addition tasks
        for i in range(5):
            payload = {"x": i, "y": i * 2}
            response = requests.post(f"{BASE_URL}/add", json=payload)
            assert response.status_code == 202
            task_ids.append(response.json()["task_id"])
        
        # Verify all tasks complete successfully
        for i, task_id in enumerate(task_ids):
            result = self.wait_for_task(task_id)
            assert result["status"] == "SUCCESS"
            expected = i + (i * 2)  # x + y
            assert result["result"] == expected


class TestIntegration:
    """Integration tests for complete workflows"""

    def test_complete_workflow(self):
        """Test a complete user workflow"""
        # 1. Check API health
        ping = requests.get(f"{BASE_URL}/ping")
        assert ping.status_code == 200
        
        # 2. Submit a task
        response = requests.post(
            f"{BASE_URL}/add",
            json={"x": 100, "y": 200}
        )
        task_id = response.json()["task_id"]
        
        # 3. Poll for result
        max_attempts = 20
        for attempt in range(max_attempts):
            result = requests.get(f"{BASE_URL}/result/{task_id}")
            data = result.json()
            
            if data["status"] == "SUCCESS":
                assert data["result"] == 300
                break
            
            time.sleep(0.5)
        else:
            pytest.fail("Task did not complete in time")


def test_prerequisites():
    """
    Verify all prerequisites are met before running tests
    """
    errors = []
    
    # Check Flask app
    try:
        response = requests.get(f"{BASE_URL}/ping", timeout=2)
        if response.status_code != 200:
            errors.append("Flask app is not responding correctly")
    except requests.exceptions.ConnectionError:
        errors.append("Flask app is not running on http://localhost:5000")
    except requests.exceptions.Timeout:
        errors.append("Flask app is not responding (timeout)")
    
    if errors:
        error_msg = "Prerequisites not met:\n" + "\n".join(f"  - {e}" for e in errors)
        error_msg += "\n\nMake sure to:"
        error_msg += "\n  1. Start Redis: redis-server"
        error_msg += "\n  2. Start Celery worker: celery -A tasks worker --loglevel=info"
        error_msg += "\n  3. Start Flask app: python app.py"
        pytest.fail(error_msg)


if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v", "--tb=short"])
