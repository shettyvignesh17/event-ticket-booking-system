# Gatepass: Event Ticket Booking System

Full-stack app to browse, search, book and cancel event tickets, with admin event management.

- Backend: Python, FastAPI, SQLAlchemy, SQLite, JWT
- Frontend: React, Tailwind CSS, Vite

## Setup (Python 3.10+, Node 20+)

Terminal 1, backend (http://127.0.0.1:8000, API docs at /docs):

    cd backend
    python -m venv .venv
    .venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
    pip install -r requirements.txt
    python create_admin.py admin@example.com Admin@12345
    uvicorn app.main:app --reload

Terminal 2, frontend (http://localhost:5173):

    cd frontend
    npm install
    npm run dev

Optional: set `JWT_SECRET` (32+ characters) to stay logged in across backend restarts.

## Tests

    cd backend && python -m pytest --cov=app --cov-report=term-missing
    cd frontend && npm test

Reports: `backend/TEST_REPORT.txt`, `frontend/TEST_REPORT.txt`.

## Design decisions

- Seat changes and cancellations use conditional SQL updates, to avoid overselling or double refunds.
- Money is stored as integer paise; times are stored in UTC.
- Admins are created only by `create_admin.py`, never through public registration.
- An event with booking records cannot be deleted, so booking history is kept.

## Screenshots

_Add: login, events with filters, admin form, My Bookings (save them in `screenshots/`)._

## My AI Usage

- **Tool:** Claude (Anthropic).
- **How:** Claude generated the initial backend, frontend, tests and this README from the assessment PDF.
  The code was generated first as a whole, so it was not originally written test-first.
- **What I did:** _(write what you reviewed, changed, debugged and built test-first yourself)_
- **Reflection:** _(your own words: what saved time, what you had to fix or learn)_
