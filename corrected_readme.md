# Flask Async Task API

A minimal Flask + Celery example project providing asynchronous task execution for arithmetic operations, file processing, and demonstrating task chaining and periodic cleanup. Redis is used as both broker and result backend.

## Features
- REST API endpoints for math operations: add and multiply.
- Asynchronous execution via Celery tasks returning task IDs for later result retrieval.
- File upload endpoint that counts words in uploaded files asynchronously.
- Result polling endpoint to check task state and retrieve final results.
- Task chaining example combining arithmetic tasks (`complex_workflow`).
- Periodic cleanup task (`cleanup_task`) intended for scheduled removal of temporary files.
- Auto-created upload directory (`uploads`).

## Architecture Overview
```
Client ---> Flask API (app.py) ---> Celery Broker (Redis) <--- Celery Worker (tasks.py)
                                |                      
                                +--> Result Backend (Redis) --> /result/<task_id>
```

## Requirements
- Python 3.9+ (recommended)
- Redis server (for broker + backend) running on `localhost:6379` (or configurable via env vars)
- Virtual environment `.venv` for local isolation

## Quick Start
```bash
# 1. Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start Redis (if not already running)
# Linux/macOS example: redis-server
# Windows: Use Redis provided via WSL, Docker, or Memurai/Redis for Windows.

# 4. Start Celery worker (in a new terminal with venv activated)
celery -A tasks worker -l info

# (Optional) Start Celery beat for periodic tasks (cleanup_task scheduling)
celery -A tasks beat -l info

# 5. Run Flask API
python app.py
```

## Configuration
Default connection URLs are hard-coded in `tasks.py`:
```python
Celery("tasks", broker="redis://localhost:6379/0", backend="redis://localhost:6379/0")
```
Override via environment variables before starting worker / app:
```bash
export CELERY_BROKER_URL=redis://localhost:6379/1
export CELERY_RESULT_BACKEND=redis://localhost:6379/1
export UPLOAD_DIR=custom_uploads
export FLASK_DEBUG=0
```
On Windows PowerShell:
```powershell
$env:CELERY_BROKER_URL="redis://localhost:6379/1"
$env:CELERY_RESULT_BACKEND="redis://localhost:6379/1"
$env:UPLOAD_DIR="custom_uploads"
$env:FLASK_DEBUG="0"
```
(You would then modify `app.py` / `tasks.py` to read these vars for full configurability; currently they are static.)

## API Endpoints
| Method | Path | Description | Request Body | Success Response |
|--------|------|-------------|--------------|------------------|
| POST | /add | Add two numbers asynchronously | `{ "x": 1, "y": 2 }` | `202 {"task_id": "<id>"}` |
| POST | /multiply | Multiply a list of numbers asynchronously | `{ "numbers": [1,2,3] }` | `202 {"task_id": "<id>"}` |
| POST | /upload | Upload a file; counts words asynchronously | multipart/form-data field `file` | `202 {"task_id": "<id>"}` |
| GET | /result/<task_id> | Poll task status/result | n/a | `200 {"status": "SUCCESS", "result": <payload>}` |
| GET | /ping | Health check | n/a | `200 {"status": "ok"}` |

### Task Results
Use `/result/<task_id>` to poll. Possible `status` values: `PENDING`, `STARTED`, `SUCCESS`, `FAILURE`, `RETRY`.
Example:
```bash
curl http://localhost:5000/result/5e5c6f92-...
```
Response:
```json
{"status": "SUCCESS", "result": 3}
```

### File Processing Output
For successful file processing:
```json
{"status": "SUCCESS", "result": {"file": "example.txt", "words": 42}}
```

## Celery Tasks (`tasks.py`)
- `add_task(x, y)`: Returns sum of two numbers.
- `multiply_task(numbers)`: Returns product of list.
- `process_file_task(filepath)`: Reads file and counts words.
- `cleanup_task()`: Scans `uploads/` removing `.tmp` files (schedule with beat).
- `complex_workflow(x, y)`: Demonstrates chaining: sum then multiply by 2.

### Task Chaining Example
```python
chain(add_task.s(2, 3) | multiply_task.s([2]))()
# Equivalent: (2+3)=5 then product([5] + [2]? Actual code multiplies 5 by each number in [2] -> 10
```

## Running Periodic Tasks
To schedule `cleanup_task`, start Celery beat and configure a schedule (requires adding a schedule dict in configuration; not yet implemented in repo). For now you can call manually:
```python
from tasks import cleanup_task
cleanup_task.delay()
```

## Testing
Minimal tests are provided in `test_files/` using `pytest`.
Run:
```bash
./run_tests.sh
# Windows (PowerShell)
./run_tests.sh
```

## Security & Production Notes
- Disable Flask debug in production.
- Validate and restrict uploaded file types & sizes; current implementation trusts filename and reads entire file.
- Consider storing uploads outside repo and using unique filenames.
- Use environment variables for secrets and broker URLs.
- Add input validation for numeric endpoints.

## Monitoring
Run Celery with `-l info` to see task progress. For advanced monitoring consider installing Flower:
```bash
pip install flower
celery -A tasks flower --port=5555
```

## Troubleshooting
- Ensure Redis is running; connection errors will prevent task queueing.
- If tasks stay `PENDING`, confirm Celery worker process is active in separate terminal.
- Check Python path & virtual environment activation if imports fail.

## License
MIT (add actual license file as needed).

## Next Steps / Improvements
- Parameterize broker/backend via environment variables in code.
- Add input validation & error handling with proper HTTP status codes.
- Implement Celery beat schedule for `cleanup_task`.
- Add Flower integration instructions.
- Add Docker compose for Redis + app + worker.
