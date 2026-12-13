# Event Ticket Booking System

[![CI](https://github.com/RUSHIKESH-SWAMI/Event-ticket-booking/actions/workflows/ci.yml/badge.svg)](https://github.com/RUSHIKESH-SWAMI/Event-ticket-booking/actions/workflows/ci.yml)

## Project Overview

A full-stack Event Ticket Booking System built with Django REST Framework, PostgreSQL, and React + TypeScript + Tailwind CSS, featuring JWT authentication, atomic concurrency-safe bookings, search & filtering, a My Bookings portal, and an Admin event management console.

## Tech Stack

_To be completed._

## Architecture & Folder Structure

```text
event-ticket-booking/
├── backend/
│   ├── config/          # Django settings, root URLs, health check
│   └── apps/
│       ├── common/      # Shared exceptions, IsAdmin, StrictPositiveIntegerField
│       ├── accounts/    # Custom User model, register/login/refresh/me
│       ├── events/      # Event CRUD, search, add-seats, seed_demo command
│       └── bookings/    # Booking model, atomic book/cancel, my-bookings
└── frontend/
    └── src/
        ├── api/         # Axios client (JWT refresh) & resource modules
        ├── types/       # TypeScript interfaces matching API contracts
        ├── context/     # AuthContext (session state & auto-login)
        ├── hooks/       # useEvents, useDebounce
        ├── components/  # Reusable UI, EventCard, SearchFilters, BookingModal
        ├── pages/       # Login, Register, Events, MyBookings, Admin, NotFound
        └── utils/       # INR currency, date formatting, error extraction
```

## Setup (Backend / Frontend / Database)

### Database (Local PostgreSQL)

1. Ensure PostgreSQL is installed and running locally.
2. Create the database role (with `CREATEDB` so `pytest-django` can create and tear down the test database) and the application database:

```bash
sudo -u postgres psql -c "CREATE ROLE event_booking WITH LOGIN PASSWORD 'event_booking_pass' CREATEDB;"
sudo -u postgres createdb -O event_booking event_booking
```

3. Copy `.env.example` to `.env` at the repository root and update the values if your local PostgreSQL credentials or secret key differ:

```bash
cp .env.example .env
```

Fill in the variables in `.env`:

- `DJANGO_SECRET_KEY`: a strong random string for local/production signing
- `DJANGO_DEBUG`: `True` for local development
- `DJANGO_ALLOWED_HOSTS`: comma-separated hostnames (e.g., `localhost,127.0.0.1`)
- `POSTGRES_DB`: `event_booking`
- `POSTGRES_USER`: `event_booking`
- `POSTGRES_PASSWORD`: `event_booking_pass` (or your chosen password)
- `POSTGRES_HOST`: `localhost`
- `POSTGRES_PORT`: `5432`
- `CORS_ALLOWED_ORIGINS`: comma-separated frontend origins (e.g., `http://localhost:5173,http://127.0.0.1:5173`)

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
python manage.py migrate
python manage.py runserver
```

#### Creating an Admin User

Public registration always creates standard `user` accounts. Create an admin user via Django's `createsuperuser` command, which sets `role="admin"`, `is_staff=True`, and `is_superuser=True`:

```bash
cd backend
.venv/bin/python manage.py createsuperuser
```

#### Seeding Demo Data

Populate demo accounts and 12 upcoming events across all 4 categories (idempotent):

```bash
cd backend
.venv/bin/python manage.py seed_demo
```

Demo credentials created by `seed_demo`:
- **Admin:** `admin@demo.com` / `Admin@12345`
- **User:** `user@demo.com` / `User@12345`

### Frontend

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Frontend `.env` variables:
- `VITE_API_URL`: backend API base URL (default `http://localhost:8000/api`)

## Running Tests

### Backend

Tests run against local PostgreSQL via `pytest-django`:

```bash
cd backend
.venv/bin/pytest --cov=apps --cov-report=term-missing
.venv/bin/ruff check .
.venv/bin/ruff format --check .
```

### Frontend

Tests run with Vitest, React Testing Library, `@testing-library/user-event`, and MSW:

```bash
cd frontend
npm test
npm run test:coverage
npm run lint
npm run build
```

## Continuous Integration (CI)

GitHub Actions (`.github/workflows/ci.yml`) runs on every `push` and `pull_request` to `main`:
- **Backend job:** Python 3.12 + PostgreSQL 16 service, `ruff check .`, `ruff format --check .`, and `pytest --cov=apps --cov-report=term-missing --cov-fail-under=90`.
- **Frontend job:** Node 20, `npm ci`, `npm run lint`, `npm run test:coverage`, and `npm run build`.

## API Endpoints

All API errors follow a consistent JSON envelope:

```json
{
  "error": {
    "code": "<machine_readable_code>",
    "message": "<human readable>",
    "details": {}
  }
}
```

### Health Check

- **`GET /api/health`** _(Public)_
  - **Response `200 OK`:**
    ```json
    {
      "status": "ok"
    }
    ```

### Authentication

- **`POST /api/auth/register`** _(Public)_
  - **Request:**
    ```json
    {
      "email": "alice@example.com",
      "password": "StrongPassword123!",
      "first_name": "Alice",
      "last_name": "Smith"
    }
    ```
    (`first_name` and `last_name` are optional; any `role` field sent by the client is ignored.)
  - **Response `201 Created`:**
    ```json
    {
      "id": 1,
      "email": "alice@example.com",
      "first_name": "Alice",
      "last_name": "Smith",
      "role": "user"
    }
    ```
  - **Errors:** `400 Bad Request` (`validation_error` for invalid email, missing fields, or weak password), `409 Conflict` (`email_already_exists` for duplicate email, case-insensitive).

- **`POST /api/auth/login`** _(Public)_
  - **Request:**
    ```json
    {
      "email": "alice@example.com",
      "password": "StrongPassword123!"
    }
    ```
  - **Response `200 OK`:**
    ```json
    {
      "access": "<jwt-access-token>",
      "refresh": "<jwt-refresh-token>",
      "user": {
        "id": 1,
        "email": "alice@example.com",
        "first_name": "Alice",
        "last_name": "Smith",
        "role": "user"
      }
    }
    ```
  - **Errors:** `400 Bad Request` (`validation_error`), `401 Unauthorized` (`invalid_credentials` with generic message `"Invalid email or password."`).

- **`GET /api/auth/me`** _(Protected: `Authorization: Bearer <access_token>`)_
  - **Response `200 OK`:**
    ```json
    {
      "id": 1,
      "email": "alice@example.com",
      "first_name": "Alice",
      "last_name": "Smith",
      "role": "user"
    }
    ```
  - **Errors:** `401 Unauthorized` (`not_authenticated` or `token_not_valid`).

### Events _(All Protected: `Authorization: Bearer <access_token>`)_

- **`POST /api/events`** _(Admin only)_
  - **Request:**
    ```json
    {
      "event_code": "ROCK-2026",
      "name": "Summer Rock Fest",
      "venue": "Grand Arena",
      "category": "concert",
      "date_time": "2027-06-15T19:00:00Z",
      "ticket_price": "75.50",
      "seats_available": 250
    }
    ```
  - **Response `201 Created`:**
    ```json
    {
      "id": 1,
      "event_code": "ROCK-2026",
      "name": "Summer Rock Fest",
      "venue": "Grand Arena",
      "category": "concert",
      "date_time": "2027-06-15T19:00:00Z",
      "ticket_price": "75.50",
      "seats_available": 250,
      "has_started": false,
      "is_sold_out": false,
      "created_at": "2026-12-13T13:00:00Z",
      "updated_at": "2026-12-13T13:00:00Z"
    }
    ```
  - **Errors:** `400 Bad Request` (`validation_error`), `403 Forbidden` (`permission_denied`), `409 Conflict` (`duplicate_event_code`).

- **`GET /api/events`** _(Any authenticated user)_
  - Returns all upcoming events (`date_time > now`), ordered by `date_time` ascending.
  - **Response `200 OK`:** JSON array of event objects.

- **`GET /api/events/search`** _(Any authenticated user)_
  - Filter upcoming events using optional, combinable (`AND`) query parameters:
    - `name` (case-insensitive partial match)
    - `venue` (case-insensitive partial match)
    - `category` (`concert`, `conference`, `sports`, `theatre`)
    - `date_from`, `date_to` (ISO `YYYY-MM-DD`, inclusive)
    - `min_price`, `max_price` (decimal `>= 0`, inclusive)
  - **Examples:**
    - `GET /api/events/search?name=rock&category=concert`
    - `GET /api/events/search?date_from=2027-06-01&date_to=2027-06-30&max_price=100.00`
  - **Errors:** `400 Bad Request` (`validation_error` for invalid types/categories or inverted ranges `date_from > date_to` / `min_price > max_price`).

- **`GET /api/events/:id`** _(Any authenticated user)_
  - **Response `200 OK`:** single event object.
  - **Errors:** `404 Not Found` (`not_found`).

- **`PUT /api/events/:id`** _(Admin only)_
  - Full update with the same validation rules as creation; updating to another event's `event_code` returns `409 Conflict` (`duplicate_event_code`), while keeping the event's own code is allowed.
  - **Response `200 OK`:** updated event object.

- **`DELETE /api/events/:id`** _(Admin only)_
  - **Response `204 No Content`**.
  - **Errors:** `403 Forbidden`, `404 Not Found`.

- **`POST /api/events/:id/add-seats`** _(Admin only)_
  - **Request:**
    ```json
    {
      "seats": 50
    }
    ```
    (`seats` must be a strict whole integer `>= 1`; floats, booleans, strings, and `<= 0` are rejected with `400`.)
  - **Response `200 OK`:** updated event object with incremented `seats_available`.

### Bookings _(All Protected: `Authorization: Bearer <access_token>`)_

- **`POST /api/events/:id/book`**
  - **Request:**
    ```json
    {
      "tickets": 2
    }
    ```
  - **Response `201 Created`:**
    ```json
    {
      "id": 1,
      "event": {
        "id": 1,
        "event_code": "ROCK-2026",
        "name": "Summer Rock Fest",
        "venue": "Grand Arena",
        "category": "concert",
        "date_time": "2027-06-15T19:00:00Z",
        "ticket_price": "75.50"
      },
      "tickets": 2,
      "total_price": "151.00",
      "status": "confirmed",
      "booked_at": "2026-12-13T13:30:00Z",
      "cancelled_at": null,
      "can_cancel": true
    }
    ```
  - **Errors:** `400 Bad Request` (`validation_error`, `insufficient_seats`, or `event_already_started`), `404 Not Found` (`not_found`).

- **`GET /api/bookings/me`**
  - Returns the authenticated user's bookings, newest first (`-booked_at`), including event summary and `can_cancel` (`true` only when `status == "confirmed"` and event has not started).
  - **Response `200 OK`:** JSON array of booking objects.

- **`POST /api/bookings/:id/cancel`**
  - Cancels the owner's booking before the event starts and returns the tickets to `seats_available`.
  - **Response `200 OK`:** updated booking object (`status: "cancelled"`, `cancelled_at` populated, `can_cancel: false`).
  - **Errors:** `400 Bad Request` (`already_cancelled`, `event_already_started`), `404 Not Found` (`not_found`, including when booking belongs to another user).

## Business Rules

1. **Unique Event Code:** No two events may share an `event_code`. Codes are normalized (`strip().upper()`), enforced at both the service layer (`409` `duplicate_event_code`) and database unique constraint. Updating to another event's code is rejected, while keeping its own code is permitted.
2. **Ticket Count Validation:** `tickets` must be a strict whole integer `>= 1` and `<= seats_available`. Invalid values (including floats like `2.0`, booleans, strings, negatives, or exceeding remaining seats) are rejected with `400` and `seats_available` remains unchanged.
3. **No Past Events:** Events whose `date_time` has already passed cannot be booked (`400` `event_already_started`).
4. **Booking Record & Price Snapshot:** Every booking stores `user`, `event`, `tickets`, `total_price` (`event.ticket_price` at booking time × `tickets`), `booked_at`, and `status` (`confirmed` / `cancelled`). Subsequent event price updates do not affect existing bookings.
5. **Cancellation Rules:** Only the booking's owner can cancel, and only before the event starts. Cancelling marks the booking `cancelled`, records `cancelled_at`, and returns `tickets` to `seats_available`. A booking cannot be cancelled twice.
6. **Concurrency & Locking:** Booking, cancellation, seat additions, and event deletion run inside `transaction.atomic()` with `select_for_update()` row-level locking on the event (and booking) row so simultaneous requests cannot oversell seats or lose updates.

## Assumptions

- **Event Code Normalization:** `event_code` is trimmed and uppercased (`"  rock-01 "` → `"ROCK-01"`) before uniqueness validation and persistence, so case variants are treated as identical.
- **Future-Only Event Dates:** Creating or updating an event via the API requires `date_time` to be strictly in the future (`> now`).
- **Free Events Allowed:** `ticket_price` allows `0.00` (`>= 0`) for free events.
- **No Pagination:** Event list/search and user bookings endpoints currently return unpaginated arrays for simplicity on the initial dashboard.
- **Search Scope:** `GET /api/events/search` only returns upcoming events (`date_time > now`), never past events.
- **Cross-User Cancel Privacy:** Attempting to cancel another user's booking returns `404 Not Found` rather than `403` so booking IDs of other users are not revealed.
- **Deleting Events with Bookings:** Deleting an event with any `confirmed` booking returns `409 Conflict` (`"Event has active bookings."`). Events with only `cancelled` bookings can be deleted (their cancelled booking rows are removed first).
- **Frontend Session Storage:** JWT access/refresh tokens and user profile are stored in `localStorage` so sessions persist across page reloads, with automatic single-flight access token refresh on `401` responses.

## Screenshots

_To be completed._

## Test Report

_To be completed._

## My AI Usage

- **Tools Used:** Gemini (Google Antigravity) as a pair-programming assistant.
- **How It Was Used:** Assisted with scaffolding, writing TDD test cases and service-layer implementations, designing the React + Tailwind UI components, and configuring GitHub Actions CI.
- **Testing Workflow Note:** The backend was built with strict TDD (Red-Green-Refactor commits); frontend tests were written after the UI features to save time within the deadline.

## Live Demo

_To be completed._
