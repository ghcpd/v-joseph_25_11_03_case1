# Recommended Next Steps

1. Parameterize Configuration
   - Read broker/backend URLs and upload directory from environment variables in `tasks.py` and `app.py`.
2. Add Validation & Error Handling
   - Return 400 for missing JSON keys or invalid types; sanitize filenames for uploads.
3. Implement Celery Beat Schedule
   - Add a schedule to periodically run `cleanup_task` (e.g., every hour) via `celery.conf.beat_schedule`.
4. Add Docker / Docker Compose
   - Single command environment: Redis, Worker, Beat, Flask app.
5. Add Flower Monitoring
   - Document usage and add to requirements optionally.
6. Improve Security
   - Limit upload size, restrict allowed extensions, randomize stored filenames.
7. Structured Logging
   - Use Python `logging` module; include task IDs in logs.
8. Add Unit Tests for Tasks
   - Direct tests calling task functions without HTTP for faster feedback.
9. Implement Retry Logic
   - Configure Celery task retry on transient errors.
10. CI Integration
   - GitHub Actions workflow to run tests and lint on push.
