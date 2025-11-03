# Flask Async Task API (Corrected Documentation)

This project exposes a small Flask API that delegates work to asynchronous Celery tasks backed by Redis. It demonstrates file processing, batch math operations, chained workflows, and scheduled cleanup jobs.

## 🚀 Features

- **REST API** (`Flask`) with JSON responses and a file upload endpoint.
- **Asynchronous execution** (`Celery`) using Redis as both broker and result backend.
- **Task catalog**
  - `add_task(x, y)` – sums two numbers.
  - `multiply_task(numbers)` – multiplies an iterable of numbers.
  - `process_file_task(filepath)` – counts words of uploaded files stored in `uploads/`.
  - `cleanup_task()` – purges stale `.tmp` files; intended to run from Celery Beat.
  - `complex_workflow(x, y)` – example Celery chain combining `add_task` and `multiply_task`.
- **Result polling** endpoint for retrieving task status and return values.
- **Health check** endpoint for basic availability monitoring.

---

## 🧱 Prerequisites

| Requirement | Notes |
|-------------|-------|
| Python 3.10+ | Project ships with a `.venv` virtual environment. |
| Redis 6+     | Serves as Celery broker/result backend (`redis://localhost:6379/0`). |
| Celery CLI   | Installed alongside `celery` Python package. |
| (Optional) Docker | Easiest way to run Redis locally if you do not already have it. |

> 💡 **Windows users**: This README assumes PowerShell. Adapt commands for other shells as needed.

---

## 🔧 Setup

1. **Clone the repository**
   ```powershell
   git clone <repo-url>
   cd mix2-arm1-stage1-s40
   ```

2. **Activate the provided virtual environment**
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

3. **Install project dependencies**
   ```powershell
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. **Start Redis**
   - **Docker**:
     ```powershell
     docker run --name redis-task-api -p 6379:6379 redis:7
     ```
   - **Native install**: ensure `redis-server` is running and listening on `localhost:6379`.

---

## ▶️ Running the Services

Run each of the following in its own terminal (with the virtualenv activated):

1. **Celery worker** – handles async jobs
   ```powershell
   celery -A tasks worker --loglevel=info
   ```

2. **(Optional) Celery beat** – schedules `cleanup_task`
   ```powershell
   celery -A tasks beat --loglevel=info
   ```

3. **Flask API**
   ```powershell
   python app.py
   ```

The API listens on `http://127.0.0.1:5000` by default.

---

## 🌐 API Reference

All POST endpoints return `202 Accepted` with a `task_id`. Poll the `/result/<task_id>` route to retrieve `status` (`PENDING`, `STARTED`, `SUCCESS`, etc.) and `result`.

| Method | Route | Description | Request Example |
|--------|-------|-------------|-----------------|
| GET | `/ping` | Health check. | `curl http://127.0.0.1:5000/ping`
| POST | `/add` | Adds two numbers asynchronously. | `curl -X POST http://127.0.0.1:5000/add -H "Content-Type: application/json" -d '{"x": 2, "y": 4}'`
| POST | `/multiply` | Multiplies a list of numbers. | `curl -X POST http://127.0.0.1:5000/multiply -H "Content-Type: application/json" -d '{"numbers": [2,3,4]}'`
| POST | `/upload` | Uploads a file and counts the words. Saves under `uploads/`. | `curl -F "file=@notes.txt" http://127.0.0.1:5000/upload`
| GET | `/result/<task_id>` | Retrieves Celery task status & result. | `curl http://127.0.0.1:5000/result/<task_id>`

### Upload Handling
- Files are persisted in the `uploads/` directory (created automatically on startup).
- Only the filename (no path traversal) is preserved via Flask’s `FileStorage`. Adjust permissions or storage location as needed.
- The word-count result payload: `{ "file": "notes.txt", "words": 128 }`.

---

## 🛠 Background Tasks & Workflows

| Task | Purpose | How to trigger |
|------|---------|----------------|
| `cleanup_task` | Removes leftover `.tmp` files from `uploads/`. | Schedule via Celery Beat (`celery -A tasks beat`). |
| `complex_workflow` | Demonstrates chaining (`add_task` → `multiply_task`). | `from tasks import complex_workflow; complex_workflow.delay(2, 3)` in a Python shell with the virtualenv active. |

Add your own periodic schedule to `celery.conf.beat_schedule` or a dedicated config module if you extend the project.

---

## 📂 Project Structure

```
app.py               # Flask routes
tasks.py             # Celery app + task definitions
corrected_readme.md  # This document
requirements.txt     # Python dependencies
setup.sh             # Helper script to bootstrap the project
run_tests.sh         # Executes automated checks
test_files/          # Minimal integration tests
```

---

## ✅ Testing

Run the automated checks after activating the virtualenv:
```powershell
./run_tests.sh
```
On Windows PowerShell, you can invoke the commands inside the script manually:
```powershell
pytest -q
```

---

## ❗ Troubleshooting

- **Tasks stuck in `PENDING`** → Verify the Celery worker is running and able to reach Redis.
- **Connection refused errors** → Ensure Redis is accessible at `localhost:6379` or update the broker/ backend URLs in `tasks.py`.
- **File permission issues** → Confirm the `uploads/` directory is writable by the Flask process.

---

## 📜 License

Add your project license information here.
