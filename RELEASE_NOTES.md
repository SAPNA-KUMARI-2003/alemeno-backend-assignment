# Release notes — Credit Approval System

Version: 1.0 — Final submission

Summary
- Implemented a Django 6 / DRF backend for the Credit Approval System assignment.
- Background ingestion tasks using Celery (written to be usable synchronously for local runs).
- Dockerized (Postgres + Redis + Web + Worker) configuration in `docker-compose.yml`.
- Endpoints implemented: `/api/register`, `/api/check-eligibility`, `/api/create-loan`, `/api/view-loan/{id}`, `/api/view-loans/{customer_id}`.
- Unit tests and edge-case tests included; test suite passes locally using SQLite: `py runtests.py` (7 tests included).

Notes
- For local development you can run without Docker using SQLite (see README).
- For production-like testing use Docker Compose (requires Docker installed).

Files to review for grading
- `credit_approval/loans/models.py` — data models
- `credit_approval/loans/views.py` — endpoints and business logic
- `credit_approval/loans/tasks.py` — ingestion tasks
- `credit_approval/loans/tests.py`, `credit_approval/loans/tests_more.py`, `credit_approval/loans/test_edgecases.py` — tests
- `docker-compose.yml` and `Dockerfile` — containerization

What remains (optional)
- Add more exhaustive tests for edge boundaries (e.g., tenure extremes).  
- Optionally add authentication, logging config, and monitoring for production readiness.

Contact
- If you want changes or additions before final push to GitHub, tell me which items to prioritize and I’ll apply them and run tests again.
