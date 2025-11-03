import os
import tasks

import pytest

# Force Celery to execute tasks synchronously during tests
tasks.celery.conf.update(task_always_eager=True, task_eager_propagates=True)


def test_add_task_returns_sum():
    async_result = tasks.add_task.delay(2, 3)
    assert async_result.get(timeout=1) == 5


def test_multiply_task_returns_product():
    async_result = tasks.multiply_task.delay([2, 3, 4])
    assert async_result.get(timeout=1) == 24


def test_process_file_task_counts_words(tmp_path):
    sample_file = tmp_path / "sample.txt"
    sample_file.write_text("hello async world")

    async_result = tasks.process_file_task.delay(str(sample_file))
    payload = async_result.get(timeout=2)

    assert payload["file"] == "sample.txt"
    assert payload["words"] == 3


def test_cleanup_task_removes_tmp_files(tmp_path, monkeypatch):
    uploads_dir = tmp_path / "uploads"
    uploads_dir.mkdir()
    (uploads_dir / "keep.txt").write_text("stay")
    (uploads_dir / "remove.tmp").write_text("delete me")

    # Make Celery task look at our temporary uploads directory
    monkeypatch.chdir(tmp_path)

    async_result = tasks.cleanup_task.delay()
    payload = async_result.get(timeout=1)

    assert "remove.tmp" in payload["removed"]
    assert (uploads_dir / "keep.txt").exists()
    assert not (uploads_dir / "remove.tmp").exists()
