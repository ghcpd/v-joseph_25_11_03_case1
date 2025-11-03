# Flask Async Task API

A Flask-based REST API for asynchronous task processing using Celery and Redis. This API provides endpoints for mathematical operations, file processing, and task result retrieval with background job execution.

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Features](#features)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [API Endpoints](#api-endpoints)
- [Background Tasks](#background-tasks)
- [Usage Examples](#usage-examples)
- [Project Structure](#project-structure)
- [Troubleshooting](#troubleshooting)
- [Testing](#testing)

## Overview

This project demonstrates a complete asynchronous task processing system built with:
- **Flask** - Web framework for the REST API
- **Celery** - Distributed task queue for background job processing
- **Redis** - Message broker and result backend

The application accepts HTTP requests, queues tasks for background processing, and allows clients to retrieve results asynchronously.

## Architecture

```
Client Request → Flask API → Celery Task Queue → Redis Broker
                     ↓                              ↓
                Task ID ←─────────────────────── Worker
                     ↓
              Check Result → Redis Backend → Task Result
```

## Features

- **Asynchronous Task Processing**: Non-blocking task execution using Celery workers
- **Multiple Task Types**:
  - Mathematical operations (addition, multiplication)
  - File upload and processing
  - Workflow orchestration with task chains
  - Periodic cleanup tasks
- **Result Tracking**: Query task status and results by task ID
- **File Processing**: Upload files for background word count analysis
- **Health Monitoring**: Ping endpoint for service health checks

## Prerequisites

### System Requirements
- Python 3.8+ (tested with Python 3.13.9)
- Redis Server 6.0+

### Installing Redis

**Windows:**
```bash
# Download Redis for Windows or use WSL
# Option 1: Use Memurai (Redis-compatible)
# Download from https://www.memurai.com/

# Option 2: Use WSL with Ubuntu
wsl --install
wsl
sudo apt update
sudo apt install redis-server
```

**Linux/macOS:**
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install redis-server

# macOS
brew install redis
```

## Installation

### 1. Clone the Repository
```bash
git clone <repository-url>
cd sonnet_4.5
```

### 2. Create Virtual Environment
```bash
python -m venv .venv
```

### 3. Activate Virtual Environment

**Windows PowerShell:**
```powershell
.\.venv\Scripts\Activate.ps1
```

**Windows CMD:**
```cmd
.venv\Scripts\activate.bat
```

**Linux/macOS:**
```bash
source .venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

## Configuration

### Environment Variables (Optional)

Create a `.env` file for custom configuration:

```env
# Flask Configuration
FLASK_PORT=5000
FLASK_DEBUG=True

# Redis Configuration
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# Upload Configuration
UPLOAD_DIR=uploads
```

### Default Configuration

If no environment variables are set, the application uses:
- Flask port: `5000`
- Redis broker: `redis://localhost:6379/0`
- Redis backend: `redis://localhost:6379/0`
- Upload directory: `uploads/`

## Running the Application

The application requires **three separate processes** to run:

### 1. Start Redis Server

**Windows (Memurai):**
```powershell
memurai
```

**Linux/macOS:**
```bash
redis-server
```

Verify Redis is running:
```bash
redis-cli ping
# Should respond with: PONG
```

### 2. Start Celery Worker

Open a new terminal, activate the virtual environment, and run:

**Windows:**
```powershell
.\.venv\Scripts\Activate.ps1
celery -A tasks worker --loglevel=info --pool=solo
```

**Linux/macOS:**
```bash
source .venv/bin/activate
celery -A tasks worker --loglevel=info
```

You should see output indicating the worker is ready and listing available tasks:
```
[tasks]
  . tasks.add_task
  . tasks.multiply_task
  . tasks.process_file_task
  . tasks.cleanup_task
  . tasks.complex_workflow
```

### 3. Start Flask Application

Open another terminal, activate the virtual environment, and run:

```bash
.\.venv\Scripts\Activate.ps1  # Windows
source .venv/bin/activate     # Linux/macOS

python app.py
```

The API will be available at `http://localhost:5000`

## API Endpoints

### 1. POST /add

Add two numbers asynchronously.

**Request:**
```bash
curl -X POST http://localhost:5000/add \
  -H "Content-Type: application/json" \
  -d '{"x": 10, "y": 5}'
```

**Response:**
```json
{
  "task_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Status Code:** `202 Accepted`

---

### 2. POST /multiply

Multiply an array of numbers asynchronously.

**Request:**
```bash
curl -X POST http://localhost:5000/multiply \
  -H "Content-Type: application/json" \
  -d '{"numbers": [2, 3, 4]}'
```

**Response:**
```json
{
  "task_id": "650e8400-e29b-41d4-a716-446655440001"
}
```

**Status Code:** `202 Accepted`

---

### 3. POST /upload

Upload a file for background processing (word count analysis).

**Request:**
```bash
curl -X POST http://localhost:5000/upload \
  -F "file=@sample.txt"
```

**Response:**
```json
{
  "task_id": "750e8400-e29b-41d4-a716-446655440002"
}
```

**Status Code:** `202 Accepted`

**Note:** Uploaded files are saved to the `uploads/` directory.

---

### 4. GET /result/<task_id>

Retrieve the status and result of a task.

**Request:**
```bash
curl http://localhost:5000/result/550e8400-e29b-41d4-a716-446655440000
```

**Response (Pending):**
```json
{
  "status": "PENDING",
  "result": null
}
```

**Response (Success):**
```json
{
  "status": "SUCCESS",
  "result": 15
}
```

**Response (Failure):**
```json
{
  "status": "FAILURE",
  "result": "Error message here"
}
```

**Possible Status Values:**
- `PENDING` - Task is waiting to be executed
- `STARTED` - Task has been started
- `SUCCESS` - Task completed successfully
- `FAILURE` - Task failed with an error
- `RETRY` - Task is being retried

---

### 5. GET /ping

Health check endpoint.

**Request:**
```bash
curl http://localhost:5000/ping
```

**Response:**
```json
{
  "status": "ok"
}
```

**Status Code:** `200 OK`

## Background Tasks

### Available Tasks

#### 1. add_task(x, y)
- **Purpose:** Add two numbers
- **Execution Time:** ~1 second
- **Location:** `tasks.py` line 6-9

#### 2. multiply_task(numbers)
- **Purpose:** Multiply an array of numbers
- **Input:** List of numbers
- **Execution Time:** ~1 second
- **Location:** `tasks.py` line 11-16

#### 3. process_file_task(filepath)
- **Purpose:** Count words in an uploaded file
- **Execution Time:** ~2 seconds
- **Returns:** `{"file": "filename.txt", "words": 42}`
- **Location:** `tasks.py` line 18-23

#### 4. cleanup_task()
- **Purpose:** Remove temporary files (*.tmp) from uploads directory
- **Returns:** List of removed files
- **Location:** `tasks.py` line 25-31
- **Note:** Can be scheduled with Celery Beat for periodic execution

#### 5. complex_workflow(x, y)
- **Purpose:** Demonstrates task chaining
- **Workflow:** Adds x + y, then multiplies result by 2
- **Location:** `tasks.py` line 33-35

### Task Chaining Example

The `complex_workflow` demonstrates Celery's task chaining:
```python
chain(add_task.s(x, y) | multiply_task.s([2]))()
```
This creates a pipeline: `(x + y) * 2`

## Usage Examples

### Example 1: Complete Workflow - Addition

```bash
# Step 1: Submit addition task
TASK_ID=$(curl -s -X POST http://localhost:5000/add \
  -H "Content-Type: application/json" \
  -d '{"x": 10, "y": 5}' | jq -r '.task_id')

# Step 2: Check result (may need to wait ~1 second)
curl http://localhost:5000/result/$TASK_ID

# Expected result: {"status": "SUCCESS", "result": 15}
```

### Example 2: File Upload and Processing

```bash
# Create a test file
echo "Hello world this is a test file" > test.txt

# Upload and process
TASK_ID=$(curl -s -X POST http://localhost:5000/upload \
  -F "file=@test.txt" | jq -r '.task_id')

# Check result
curl http://localhost:5000/result/$TASK_ID

# Expected: {"status": "SUCCESS", "result": {"file": "test.txt", "words": 7}}
```

### Example 3: Multiplication

```bash
# Multiply 2 * 3 * 4 = 24
TASK_ID=$(curl -s -X POST http://localhost:5000/multiply \
  -H "Content-Type: application/json" \
  -d '{"numbers": [2, 3, 4]}' | jq -r '.task_id')

curl http://localhost:5000/result/$TASK_ID

# Expected: {"status": "SUCCESS", "result": 24}
```

## Project Structure

```
sonnet_4.5/
├── app.py                 # Flask application and API endpoints
├── tasks.py               # Celery tasks and worker configuration
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── setup.sh              # Setup script for Linux/macOS
├── .venv/                # Virtual environment (created during setup)
├── uploads/              # Directory for uploaded files (auto-created)
└── test_files/           # Test files and examples
    ├── test_api.py       # API integration tests
    └── sample.txt        # Sample file for upload testing
```

## Troubleshooting

### Issue: "Connection refused" error

**Cause:** Redis is not running

**Solution:**
```bash
# Check if Redis is running
redis-cli ping

# Start Redis if not running
redis-server  # Linux/macOS
memurai       # Windows
```

### Issue: Tasks stay in PENDING status

**Cause:** Celery worker is not running

**Solution:**
```bash
# Start Celery worker in a separate terminal
celery -A tasks worker --loglevel=info --pool=solo  # Windows
celery -A tasks worker --loglevel=info              # Linux/macOS
```

### Issue: "ModuleNotFoundError" when running

**Cause:** Dependencies not installed or wrong Python environment

**Solution:**
```bash
# Ensure virtual environment is activated
.\.venv\Scripts\Activate.ps1  # Windows
source .venv/bin/activate     # Linux/macOS

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: File upload fails

**Cause:** `uploads/` directory doesn't exist (should be auto-created)

**Solution:**
```bash
mkdir uploads
```

## Testing

Run the test suite:

```bash
# Linux/macOS
./run_tests.sh

# Windows PowerShell
.\.venv\Scripts\Activate.ps1
pytest test_files/test_api.py -v
```

Tests verify:
- All API endpoints respond correctly
- Tasks execute and return results
- File uploads are processed
- Error handling works properly

## Development

### Running in Development Mode

The application runs in debug mode by default (`debug=True` in `app.py`). This provides:
- Auto-reload on code changes
- Detailed error pages
- Interactive debugger

**For production, disable debug mode:**
```python
# app.py
if __name__ == "__main__":
    app.run(port=5000, debug=False)
```

### Adding New Tasks

1. Define the task in `tasks.py`:
```python
@celery.task
def my_new_task(param):
    # Your task logic
    return result
```

2. Create an endpoint in `app.py`:
```python
@app.route("/my-endpoint", methods=["POST"])
def my_endpoint():
    data = request.json
    result = my_new_task.delay(data.get("param"))
    return jsonify({"task_id": result.id}), 202
```

3. Restart the Celery worker to register the new task

## License

This project is provided as-is for educational and demonstration purposes.

## Support

For issues, questions, or contributions, please open an issue in the project repository.
