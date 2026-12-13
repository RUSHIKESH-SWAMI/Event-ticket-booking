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

_To be completed._

### Frontend

_To be completed._

## Running Tests

_To be completed._

## API Endpoints

_To be completed._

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
