# Flask Async Task API

A minimal Flask REST API backed by Celery workers and Redis for running long-running jobs in the background. Clients submit work (math operations, file processing) over HTTP and poll for completion asynchronously.

## Features
- REST endpoints for addition, multiplication, file uploads, and task status polling.
- Celery task queue configured with Redis broker/backend for asynchronous execution.
- File processing workers that store uploads under `uploads/` and return word counts.
- Optional scheduled cleanup task for stale temporary files in the upload directory.
- Example chained workflow showing how to compose multiple Celery tasks.
- Lightweight health check endpoint for monitoring.

## Prerequisites
- Python 3.9+
- Redis server available at `redis://localhost:6379/0` (adjustable via Celery configuration in `tasks.py`).
- Bash shell (for `setup.sh` and `run_tests.sh`) or execute the commands manually on another shell.

## Quick Start

```bash
# Clone the repo, then from the project root run:
./setup.sh
```

This script creates a Python virtual environment named `.venv`, installs dependencies from `requirements.txt`, and prepares the `uploads/` directory.

If you prefer manual setup:

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows use: .venv\Scripts\activate
pip install -r requirements.txt
mkdir -p uploads
```

## Running the Services

Start the Flask API:

```bash
source .venv/bin/activate  # or `.venv\Scripts\activate`
python app.py
```

Start at least one Celery worker in another terminal so queued jobs can run:

```bash
source .venv/bin/activate
celery -A tasks worker --loglevel=info
```

(Optional) Launch Celery Beat to schedule periodic cleanup of temporary upload files:

```bash
source .venv/bin/activate
celery -A tasks beat --loglevel=info  # configure a schedule in Celery settings before running
```

## API Endpoints

### `POST /add`
Add two numbers asynchronously.

Payload:
```json
{"x": 1, "y": 2}
```
Response:
```json
{"task_id": "<celery-task-id>"}
```

### `POST /multiply`
Multiply a list of numbers asynchronously.

Payload:
```json
{"numbers": [2, 3, 4]}
```
Response mirrors `/add`.

### `POST /upload`
Upload a file (multipart/form-data). The file is stored under `uploads/` and a word-count task is queued.

Example using `curl`:
```bash
curl -F "file=@document.txt" http://localhost:5000/upload
```

### `GET /result/<task_id>`
Poll for the status/result of a previously queued job. Returns Celery status (`PENDING`, `STARTED`, `SUCCESS`, `FAILURE`) and, when complete, the task payload (e.g., math result or file stats).

### `GET /ping`
Simple health check returning `{"status": "ok"}`.

## Background Tasks
- `tasks.process_file_task(filepath)`: Reads an uploaded file and returns a word count summary.
- `tasks.cleanup_task()`: Removes any `.tmp` files from `uploads/`. Schedule this via Celery Beat or run manually from a Celery worker shell.
- `tasks.complex_workflow(x, y)`: Demonstrates chaining tasks by adding numbers first and then multiplying the result. Trigger via Python shell with the Celery app imported.

## Configuration
- Update the Redis broker/backend URL in `tasks.py` if you deploy Redis elsewhere or use a different backend.
- Change the upload directory by editing `UPLOAD_DIR` in `app.py`.
- Consider enabling Celery reliability options (acks late, retries) or using environment variables for configuration in production.

## Testing
Run the bundled smoke tests:

```bash
./run_tests.sh
```

Tests use Pytest with Celery eager mode to avoid requiring a live worker.

## Troubleshooting
- `ConnectionError: Error 111 connecting to localhost:6379`: Ensure Redis is running and reachable.
- API returns `202` but task never completes: Verify a Celery worker is active and connected to the same broker/backend.
- Uploaded files missing: Confirm the process has write access to `uploads/` or change the path in `app.py`.
