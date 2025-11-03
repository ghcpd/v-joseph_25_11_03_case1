# Flask Async Task API

A simple API to add numbers.

## Installation

```bash
pip install flask celery redis
```

## Run

```bash
python app.py
```

## API

### POST /add

Add two numbers.

```bash
curl -X POST http://localhost:5000/add -H "Content-Type: application/json" -d '{"x":1,"y":2}'
```

## Example

Everything runs on localhost.
