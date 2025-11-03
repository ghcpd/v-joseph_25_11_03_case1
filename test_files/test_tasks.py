import os
import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import tasks
from tasks import add_task, multiply_task, process_file_task, cleanup_task


@pytest.fixture(autouse=True)
def eager_and_fast(monkeypatch):
    """Force Celery tasks to execute synchronously and skip artificial delays."""
    tasks.celery.conf.update(
        task_always_eager=True,
        task_eager_propagates=True,
        task_store_eager_result=True,
    )
    monkeypatch.setattr(tasks.time, "sleep", lambda _: None)
    yield
    # Reset flags so other invocations behave normally
    tasks.celery.conf.update(
        task_always_eager=False,
        task_eager_propagates=False,
        task_store_eager_result=False,
    )


def test_add_task_delay_returns_sum():
    result = add_task.delay(4, 6)
    assert result.get(timeout=1) == 10


def test_multiply_task_handles_iterables():
    assert multiply_task.run([2, 3, 4]) == 24


def test_process_file_task_counts_words(tmp_path):
    sample = tmp_path / "sample.txt"
    sample.write_text("hello world from celery")
    output = process_file_task.run(str(sample))
    assert output == {"file": "sample.txt", "words": 4}


def test_cleanup_task_removes_tmp_files(tmp_path, monkeypatch):
    uploads_dir = tmp_path / "uploads"
    uploads_dir.mkdir()
    (uploads_dir / "keep.txt").write_text("persist")
    (uploads_dir / "trash.tmp").write_text("throw me away")

    original_cwd = os.getcwd()
    os.chdir(tmp_path)
    try:
        report = cleanup_task.run()
    finally:
        os.chdir(original_cwd)

    assert report == {"removed": ["trash.tmp"]}
    assert (uploads_dir / "keep.txt").exists()
    assert not (uploads_dir / "trash.tmp").exists()
