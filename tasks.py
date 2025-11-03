from celery import Celery, chain
import time, os, json

celery = Celery("tasks", broker="redis://localhost:6379/0", backend="redis://localhost:6379/0")

@celery.task
def add_task(x, y):
    time.sleep(1)
    return x + y

@celery.task
def multiply_task(numbers):
    time.sleep(1)
    product = 1
    for n in numbers:
        product *= n
    return product

@celery.task
def process_file_task(filepath):
    time.sleep(2)
    with open(filepath) as f:
        data = f.read()
    word_count = len(data.split())
    return {"file": os.path.basename(filepath), "words": word_count}

@celery.task
def cleanup_task():
    """Periodic cleanup task"""
    folder = "uploads"
    removed = []
    for f in os.listdir(folder):
        if f.endswith(".tmp"):
            os.remove(os.path.join(folder, f))
            removed.append(f)
    return {"removed": removed}

@celery.task
def complex_workflow(x, y):
    return chain(add_task.s(x, y) | multiply_task.s([2]))()
