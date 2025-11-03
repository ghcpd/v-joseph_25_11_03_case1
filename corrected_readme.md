# Flask Async Task API

A Flask application that exposes arithmetic and file-processing endpoints backed by Celery workers and Redis. Requests are accepted over HTTP and dispatched to asynchronous tasks so the API remains responsive while work is processed in the background.

---

## 🚀 Features

- **Arithmetic task queue**: `/add` and `/multiply` enqueue Celery jobs for addition and multiplication (`tasks.add_task`, `tasks.multiply_task`).
- **File ingestion pipeline**: `/upload` stores uploaded files in the `uploads/` directory and triggers `tasks.process_file_task` to calculate word counts.
- **Result polling endpoint**: `/result/<task_id>` surfaces Celery task status and results for any enqueued job.
- **Health check**: `/ping` reports basic application health for monitoring and liveness probes.
- **Background maintenance**: `tasks.cleanup_task` removes stale temporary uploads; `tasks.complex_workflow` demonstrates chained task orchestration with `celery.chain`.

---

## 📦 Project Structure

```
├── app.py              # Flask API entry point
├── tasks.py            # Celery task definitions and broker configuration
├── corrected_readme.md # This document
├── defects.txt         # Documentation gaps identified from source review
├── requirements.txt    # Application & test dependencies
├── run_tests.sh        # Helper to execute automated tests
├── setup.sh            # Environment bootstrap script
└── test_files/
    └── test_tasks.py   # Minimal pytest coverage for Celery task logic
```

---

## ✅ Prerequisites

| Requirement | Details |
| ----------- | ------- |
| Python      | 3.10+ (project ships with `.venv` virtual environment) |
| Redis       | Accessible on `redis://localhost:6379/0` for Celery broker and result backend |
| Node/Other  | Not required |

> 💡 Adjust the Redis connection string via `CELERY_BROKER_URL` and `CELERY_RESULT_BACKEND` environment variables if your Redis is hosted elsewhere. See the configuration section below.

---

## 🛠️ Setup

### 1. Activate the provided virtual environment (Windows PowerShell example)

```powershell
Set-Location "D:/mins_project/model_test/Documentation & knowledge/test1103/mix3-stage1-s100"
.venv\Scripts\Activate.ps1
```

For Unix/macOS:

```bash
cd /path/to/mix3-stage1-s100
source .venv/bin/activate
```

### 2. Install Python dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Start Redis

- **Docker**: `docker run --name redis -p 6379:6379 redis:7`
- **Local install**: Follow [Redis documentation](https://redis.io/docs/latest/operate/oss_and_stack/install/install-redis/) to start the server.

### 4. Run application services

Open two shells inside the activated virtual environment:

1. **Flask API**
   ```bash
   python app.py
   ```
2. **Celery worker**
   ```bash
   celery -A tasks worker --loglevel=info
   ```

Optional: schedule the periodic cleanup task using Celery beat or any scheduler of your choice (see **Background jobs** below).

---

## 🌐 API Endpoints

| Method | Route | Description | Related Task |
| ------ | ----- | ----------- | ------------ |
| POST   | `/add` | Enqueue addition of two numbers `{ "x": 2, "y": 3 }` | `tasks.add_task` |
| POST   | `/multiply` | Enqueue multiplication of an array `{ "numbers": [2, 3, 4] }` | `tasks.multiply_task` |
| POST   | `/upload` | Accepts `multipart/form-data` with a `file` field; stores file under `uploads/` and triggers word-count processing | `tasks.process_file_task` |
| GET    | `/result/<task_id>` | Poll task state/result returned from `.delay()` calls | Any Celery task |
| GET    | `/ping` | Lightweight health indicator for monitoring | N/A |

### Example invocation

```bash
curl -X POST http://localhost:5000/add \
     -H "Content-Type: application/json" \
     -d '{"x": 5, "y": 8}'
# => { "task_id": "<celery-task-id>" }

curl http://localhost:5000/result/<celery-task-id>
# => { "status": "SUCCESS", "result": 13 }
```

---

## 📂 File Processing Pipeline

1. `/upload` saves each file in the `uploads/` folder (created automatically by `app.py`).
2. `tasks.process_file_task` reads the file contents and returns `{ "file": <name>, "words": <count> }`.
3. Results can be retrieved through `/result/<task_id>` once processing finishes.
4. Temporary `.tmp` files can be cleaned by invoking `tasks.cleanup_task.delay()` manually or scheduling it with Celery Beat/cron.

Remember to manage the `uploads/` directory according to your storage and compliance policies.

---

## 🔧 Configuration

| Variable | Default | Purpose |
| -------- | ------- | ------- |
| `CELERY_BROKER_URL` | `redis://localhost:6379/0` | Override Celery broker location |
| `CELERY_RESULT_BACKEND` | `redis://localhost:6379/0` | Override Celery result backend |
| `UPLOAD_DIR` | `uploads` | Directory where uploaded files are stored |
| `FLASK_APP_PORT` | `5000` (via `app.py`) | Change the API port by exporting `PORT` and modifying `app.py` or running via `flask run` |

To run Celery eagerly for development/testing:

```bash
set CELERY_TASK_ALWAYS_EAGER=1        # Windows
export CELERY_TASK_ALWAYS_EAGER=1     # Unix/macOS
```

---

## 🧼 Background Jobs

- `tasks.cleanup_task`: Remove dangling `*.tmp` files. Schedule with Celery Beat:
  ```bash
  celery -A tasks beat --loglevel=info
  ```
- `tasks.complex_workflow`: Demonstrates task chaining using `celery.chain`. Invoke with:
  ```python
  from tasks import complex_workflow
  complex_workflow.delay(2, 3)
  ```

Documenting these jobs ensures operators know that ongoing workers and optional schedulers may be required in production.

---

## ✅ Testing

Run the lightweight pytest suite included under `test_files/`:

```bash
./run_tests.sh           # Unix/macOS
bash run_tests.sh        # Windows (Git Bash)
```

The script sets Celery to eager mode so tests can exercise tasks without a live Redis instance.

---

## 🧪 Development Tips

- Use the `/ping` endpoint for liveness checks in deployment pipelines.
- Monitor Celery queues with `celery -A tasks flower --port=5555` (install `flower` separately if desired).
- Enable Flask debug mode (already ON in `app.py`) only for development; disable/override in production using environment variables.

---

## 📄 License

Add your project license information here if applicable.
