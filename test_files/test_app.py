import io
import os
import sys
import pathlib
import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import app
from tasks import celery


@pytest.fixture(autouse=True)
def configure_celery_eager():
    original_eager = celery.conf.task_always_eager
    original_propagates = celery.conf.task_eager_propagates
    original_store = celery.conf.task_store_eager_result
    original_backend = celery.conf.result_backend
    original_broker = celery.conf.broker_url

    celery.conf.task_always_eager = True
    celery.conf.task_eager_propagates = True
    celery.conf.task_store_eager_result = True
    celery.conf.result_backend = "cache+memory://"
    celery.conf.broker_url = "memory://"
    yield
    celery.conf.task_always_eager = original_eager
    celery.conf.task_eager_propagates = original_propagates
    celery.conf.task_store_eager_result = original_store
    celery.conf.result_backend = original_backend
    celery.conf.broker_url = original_broker


@pytest.fixture
def client():
    with app.test_client() as client:
        yield client


@pytest.fixture(autouse=True)
def cleanup_uploads():
    yield
    upload_dir = "uploads"
    if os.path.exists(upload_dir):
        for name in os.listdir(upload_dir):
            path = os.path.join(upload_dir, name)
            if os.path.isfile(path):
                os.remove(path)


def _get_result(client, task_id):
    response = client.get(f"/result/{task_id}")
    assert response.status_code == 200
    return response.get_json()


def test_ping(client):
    response = client.get("/ping")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_add_and_result(client):
    response = client.post("/add", json={"x": 2, "y": 5})
    assert response.status_code == 202
    data = response.get_json()
    assert "task_id" in data

    result_data = _get_result(client, data["task_id"])
    assert result_data["status"] == "SUCCESS"
    assert result_data["result"] == 7


def test_multiply_and_result(client):
    response = client.post("/multiply", json={"numbers": [2, 3, 4]})
    assert response.status_code == 202
    data = response.get_json()
    assert "task_id" in data

    result_data = _get_result(client, data["task_id"])
    assert result_data["status"] == "SUCCESS"
    assert result_data["result"] == 24


def test_upload_and_process(client):
    file_data = io.BytesIO(b"hello world from celery")
    response = client.post(
        "/upload",
        data={"file": (file_data, "sample.txt")},
        content_type="multipart/form-data",
    )
    assert response.status_code == 202
    task_id = response.get_json()["task_id"]

    result_data = _get_result(client, task_id)
    assert result_data["status"] == "SUCCESS"
    assert result_data["result"]["file"] == "sample.txt"
    assert result_data["result"]["words"] == 4
