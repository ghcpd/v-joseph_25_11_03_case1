from flask import Flask, request, jsonify
from tasks import add_task, multiply_task, process_file_task
import os

app = Flask(__name__)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@app.route("/add", methods=["POST"])
def add():
    data = request.json
    x, y = data.get("x"), data.get("y")
    result = add_task.delay(x, y)
    return jsonify({"task_id": result.id}), 202


@app.route("/multiply", methods=["POST"])
def multiply():
    data = request.json
    nums = data.get("numbers", [])
    result = multiply_task.delay(nums)
    return jsonify({"task_id": result.id}), 202


@app.route("/upload", methods=["POST"])
def upload():
    f = request.files["file"]
    filepath = os.path.join(UPLOAD_DIR, f.filename)
    f.save(filepath)
    result = process_file_task.delay(filepath)
    return jsonify({"task_id": result.id}), 202


@app.route("/result/<task_id>")
def result(task_id):
    from tasks import celery
    res = celery.AsyncResult(task_id)
    return jsonify({"status": res.status, "result": res.result})


@app.route("/ping")
def ping():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(port=5000, debug=True)
