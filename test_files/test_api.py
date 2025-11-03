import json
import os
import threading
import time
import requests
from multiprocessing import Process

# NOTE: These tests assume the Flask app and Celery worker are running.
BASE_URL = "http://localhost:5000"


def wait_for_result(task_id, timeout=10):
    start = time.time()
    while time.time() - start < timeout:
        r = requests.get(f"{BASE_URL}/result/{task_id}")
        data = r.json()
        if data.get("status") == "SUCCESS":
            return data.get("result")
        time.sleep(0.5)
    raise TimeoutError(f"Task {task_id} did not finish in time")


def test_ping():
    r = requests.get(f"{BASE_URL}/ping")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_add_task_flow():
    r = requests.post(f"{BASE_URL}/add", json={"x": 2, "y": 3})
    assert r.status_code == 202
    task_id = r.json()["task_id"]
    result = wait_for_result(task_id)
    assert result == 5


def test_multiply_task_flow():
    r = requests.post(f"{BASE_URL}/multiply", json={"numbers": [2, 3, 4]})
    assert r.status_code == 202
    task_id = r.json()["task_id"]
    result = wait_for_result(task_id)
    assert result == 24


def test_upload_flow(tmp_path):
    test_file = tmp_path / "sample.txt"
    test_file.write_text("hello world test words")

    with open(test_file, "rb") as f:
        r = requests.post(f"{BASE_URL}/upload", files={"file": f})
    assert r.status_code == 202
    task_id = r.json()["task_id"]
    result = wait_for_result(task_id)
    assert result["file"].startswith("sample.txt")
    assert result["words"] == 4
