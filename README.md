# Event Ticket Booking System

## Project Overview

_To be completed._

## Tech Stack

_To be completed._

## Architecture & Folder Structure

_To be completed._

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

### Frontend

_To be completed._

## Running Tests

Tests run against local PostgreSQL via `pytest-django`:

```bash
cd backend
.venv/bin/pytest --cov=apps --cov-report=term-missing
.venv/bin/ruff check .
.venv/bin/ruff format --check .
```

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

## Business Rules

- **Unique Event Code:** No two events may share an `event_code`. Codes are normalized (`strip().upper()`), and uniqueness is enforced both in the service layer (returning `409` `duplicate_event_code`) and via a database unique constraint with `IntegrityError` fallback. Updating an event to another event's code is rejected, while keeping its own code is permitted.
- **Atomic Seat Additions:** Adding seats via `POST /api/events/:id/add-seats` executes inside `transaction.atomic()` with `select_for_update()` row locking to prevent lost updates under concurrency.

## Assumptions

- **Event Code Normalization:** `event_code` is trimmed and uppercased (`"  rock-01 "` → `"ROCK-01"`) before uniqueness validation and persistence, so case variants are treated as identical.
- **Future-Only Event Dates:** Creating or updating an event via the API requires `date_time` to be strictly in the future (`> now`).
- **Free Events Allowed:** `ticket_price` allows `0.00` (`>= 0`) for free events.
- **No Pagination:** Event list and search endpoints currently return unpaginated arrays for simplicity on the initial dashboard.
- **Search Scope:** `GET /api/events/search` only returns upcoming events (`date_time > now`), never past events.

## Screenshots

_To be completed._

## Test Report

_To be completed._

## My AI Usage

_To be completed._

## Live Demo

_To be completed._
