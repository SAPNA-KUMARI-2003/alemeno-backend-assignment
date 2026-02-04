# Credit Approval System (Backend Assignment)

This is an implementation of the backend assignment: Django 4, DRF, PostgreSQL, Celery (Redis), Dockerized.

Quick start (using Docker):

- docker-compose up --build
- Then run `scripts\init_dev.ps1` (Windows) to apply migrations and ingest the provided Excel files.
- web: http://localhost:8000

Endpoints:
- POST /api/register
- POST /api/check-eligibility
- POST /api/create-loan
- GET /api/view-loan/{loan_id}
- GET /api/view-loans/{customer_id}

OpenAPI/Swagger docs: http://localhost:8000/api/docs/

---

## Assumptions & Implementation Notes
- Approved limit calculation: approved_limit = 36 * monthly_income, then rounded to the nearest lakh (100,000).
- Credit score components (implemented): on-time EMI ratio (40%), number of past loans (20%), activity in current year (10%), loan approved volume relative to approved_limit (30%). If sum of current loans exceeds approved_limit, score = 0.
- EMI formula: compound interest monthly formula is used.
- Data ingestion: `customer_data.xlsx` and `loan_data.xlsx` are ingested by Celery tasks. Use `py credit_approval/manage.py ingest_data` (dispatches Celery tasks) or `scripts/init_dev.ps1` to ingest synchronously after DB is up.
