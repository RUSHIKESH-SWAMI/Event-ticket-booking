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

## Business Rules

_To be completed._

## Assumptions

_To be completed._

## Screenshots

_To be completed._

## Test Report

_To be completed._

## My AI Usage

_To be completed._

## Live Demo

_To be completed._
