# Gatepass: Event Ticket Booking System

Gatepass is a full-stack web app for booking event tickets. Users can find upcoming events, book seats and cancel their bookings, while admins manage the events.

## Features

- Registration and login secured with JWT
- Upcoming events shown as ticket-style cards with price and seats left
- Search by name, venue, category, date range and price range
- Ticket booking with a "My Bookings" page and cancellation before the event starts
- Admin tools to add, update and delete events and to add seats

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI, SQLAlchemy |
| Database | SQLite |
| Authentication | JWT, PBKDF2 password hashing |
| Frontend | React, Tailwind CSS, Vite |
| Testing | pytest, Vitest, React Testing Library |

## Screenshots

### Login
![Login page](screenshots/ticket_login.png)

### Admin view: adding and searching events
![Admin view](screenshots/ticket_2.png)

### User view: browsing and booking
![User view](screenshots/ticket_user.png)
## Screenshots

### Login
![Login page](screenshots/ticket_login.png)

### Admin view: adding and searching events
![Admin view](screenshots/ticket_2.png)

### User view: browsing and booking
![User view](screenshots/ticket_user.png)## Screenshots

### Login
![Login page](screenshots/ticket_login.png)

### Admin view: adding and searching events
![Admin view](screenshots/ticket_2.png)

### User view: browsing and booking
![User view](screenshots/ticket_user.png)
## Setup

You need Python 3.10+, Node.js 20+ and Git.

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python create_admin.py admin@example.com Admin@12345
uvicorn app.main:app --reload
```

The API runs at http://127.0.0.1:8000 and its docs are at http://127.0.0.1:8000/docs.

### Frontend

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Visit http://localhost:5173. Log in with the admin account to add events, or register a new account to book them. The admin password above is for local testing only.

Optionally set `JWT_SECRET` (32+ characters) to stay logged in across backend restarts.

## API Endpoints

| Method | Endpoint | Access |
|---|---|---|
| POST | /api/auth/register | Public |
| POST | /api/auth/login | Public |
| GET | /api/events | Logged in |
| GET | /api/events/search | Logged in |
| POST | /api/events | Admin |
| PUT | /api/events/:id | Admin |
| DELETE | /api/events/:id | Admin |
| POST | /api/events/:id/add-seats | Admin |
| POST | /api/events/:id/book | Logged in |
| GET | /api/bookings/me | Logged in |
| POST | /api/bookings/:id/cancel | Booking owner |

## Testing

```bash
cd backend
python -m pytest --cov=app --cov-report=term-missing
```

```bash
cd frontend
npm test
```

**Results:** 30 backend tests passed with 100% line coverage, and 3 frontend tests passed. Full reports are in `backend/TEST_REPORT.txt` and `frontend/TEST_REPORT.txt`.

## Design Decisions

- Conditional SQL updates prevent overselling and double cancellation.
- Money is stored as whole paise and times in UTC.
- Admins are created only with `create_admin.py`, never through public registration.
- Events with booking records cannot be deleted, which keeps booking history intact.
- Listing and search show upcoming events only.

## My AI Usage

I used Tool like Claude,gemini

 I used gemini to generate the initial filel structure of frontend ,backend and to test test cases for frontend and backend.

 I reviewed the generated code, understood the project structure, and ran the application to check whether everything was working correctly. I identified errors, fixed bugs, made necessary changes, and tested the important functionalities. I also checked the test cases and improved them wherever required.

AI helped me save time by generating the initial code and project structure. However, I still had to review the code, fix errors, and make changes to ensure everything worked properly. Through this process, I learned how to debug applications, understand different parts of a project, write and run tests, and use AI as a supporting tool during development.
