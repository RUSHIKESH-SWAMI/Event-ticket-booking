# Event Ticket Booking System

[![CI](https://github.com/RUSHIKESH-SWAMI/Event-ticket-booking/actions/workflows/ci.yml/badge.svg)](https://github.com/RUSHIKESH-SWAMI/Event-ticket-booking/actions/workflows/ci.yml)

A full-stack Event Ticket Booking System built with Django 5, Django REST Framework, PostgreSQL, and React 18 + TypeScript + Tailwind CSS. It provides JWT authentication, concurrency-safe ticket booking and cancellation using database row-level locking, multi-criteria event search, a personal bookings portal, and a role-protected Admin Console.

---

## Features

### User Features
- **Authentication:** Email-based registration (with automatic login) and JWT login (`access` + `refresh` tokens, automatic single-flight refresh on `401`).
- **Events Dashboard:** Responsive grid of upcoming events styled as ticket cards with category badges, formatted dates, INR (`₹`) pricing, low-seat warnings (`< 10`), and disabled `"Sold out"` / `"Event started"` states.
- **Search & Filter:** Debounced name/venue search combined with category, date range, and price range filters (`GET /api/events/search`), plus a collapsible mobile filter drawer.
- **Ticket Booking:** Interactive quantity stepper modal (`1` to `seats_available`) with live total price calculation and atomic seat deduction.
- **My Bookings:** Ticket history ordered newest first with `All` / `Confirmed` / `Cancelled` tabs and confirmation-guarded cancellation for upcoming confirmed bookings.

### Admin Features
- **Event Management Console:** Responsive table (cards on mobile) to create, edit, and delete events (`POST` / `PUT` / `DELETE /api/events`).
- **Inline Validation:** Shared create/edit modal with client-side checks and inline backend field errors (e.g., duplicate `event_code`).
- **Seat Inventory:** Atomic seat additions (`POST /api/events/:id/add-seats`).
- **Booking-Protected Deletion:** Prevents deleting events with active confirmed bookings (`409 Conflict`).

---

## Tech Stack

| Layer | Technology |
| --- | --- |
| **Backend** | Python 3.12, Django 5.2, Django REST Framework, `djangorestframework-simplejwt`, `django-cors-headers`, `python-decouple` |
| **Database** | PostgreSQL (via `psycopg[binary]`, no SQLite/in-memory DB) |
| **Backend Testing & Lint** | `pytest`, `pytest-django`, `pytest-cov`, `factory_boy`, `ruff` |
| **Frontend** | React, TypeScript, Vite, Tailwind CSS v4, React Router v6, Axios, `react-hot-toast`, `lucide-react` |
| **Frontend Testing & Lint** | Vitest, React Testing Library, `@testing-library/user-event`, MSW, ESLint, Prettier |
| **CI** | GitHub Actions (Python 3.12 + PostgreSQL 16 service, Node 20) |

---

## Architecture

### Layered Backend (`backend/apps/`)

```text
event-ticket-booking/
├── backend/
│   ├── config/          # Django settings, root URLs, health check
│   └── apps/
│       ├── common/      # Shared exceptions, IsAdmin, StrictPositiveIntegerField
│       ├── accounts/    # Custom User model, register/login/refresh/me
│       ├── events/      # Event CRUD, search, add-seats, seed_demo command
│       └── bookings/    # Booking model, atomic book/cancel, my-bookings
├── frontend/
│   └── src/
│       ├── api/         # Axios client (JWT refresh) & resource modules
│       ├── types/       # TypeScript interfaces matching API contracts
│       ├── context/     # AuthContext (session state & auto-login)
│       ├── hooks/       # useAuth, useEvents, useBookings, useEventForm, useDebounce
│       ├── components/  # Reusable UI, EventCard, SearchFilters, BookingModal, Admin modals
│       ├── pages/       # Login, Register, Events, MyBookings, Admin, NotFound
│       ├── test/        # Vitest setup, MSW handlers, renderWithProviders
│       └── utils/       # INR currency, date formatting, error extraction
├── docs/
│   ├── screenshots/     # UI screenshots for review
│   └── test-report/     # Redacted backend & frontend test reports
├── prompts/             # Raw AI chat exports (managed by author)
└── scripts/             # Playwright screenshot capture utility
```

**Why this architecture:**
- **Single Responsibility & Thin Views:** `views.py` only parses HTTP requests, invokes serializers/services/selectors, and returns serialized responses.
- **Testable Business Rules (`services.py`):** All invariants (atomic seat locking, price snapshots, duplicate-code checks, cancellation rules) live in pure service functions testable independently of HTTP.
- **Query Isolation (`selectors.py`):** Read/filter queries are separated from writes, keeping views clean and query logic reusable.
- **Consistent Error Envelope:** `apps/common/exceptions.py` formats every DRF and domain error into `{"error": {"code", "message", "details"}}`.

---

## Database Schema

```mermaid
erDiagram
    USER ||--o{ BOOKING : places
    EVENT ||--o{ BOOKING : receives

    USER {
        bigint id PK
        string email UK
        string first_name
        string last_name
        string role "user | admin"
        boolean is_active
        boolean is_staff
        datetime date_joined
    }

    EVENT {
        bigint id PK
        string event_code UK "normalized uppercase"
        string name
        string venue
        string category "concert | conference | sports | theatre"
        datetime date_time
        decimal ticket_price "10,2"
        int seats_available
        datetime created_at
        datetime updated_at
    }

    BOOKING {
        bigint id PK
        bigint user_id FK
        bigint event_id FK "PROTECT"
        int tickets
        decimal total_price "10,2 snapshot"
        string status "confirmed | cancelled"
        datetime booked_at
        datetime cancelled_at
    }
```

---

## API Endpoints

All API errors return:
```json
{
  "error": {
    "code": "<machine_readable_code>",
    "message": "<human_readable_message>",
    "details": {}
  }
}
```

| Method | Path | Auth | Admin? | Description |
| --- | --- | --- | --- | --- |
| `GET` | `/api/health` | Public | No | Service health check (`{"status": "ok"}`) |
| `POST` | `/api/auth/register` | Public | No | Register a standard `user` account |
| `POST` | `/api/auth/login` | Public | No | Authenticate by email and return JWT pair + user |
| `POST` | `/api/auth/refresh` | Public | No | Exchange refresh token for a new access token |
| `GET` | `/api/auth/me` | JWT | No | Return current authenticated user profile |
| `GET` | `/api/events` | JWT | No | List upcoming events (`date_time > now`) ordered ascending |
| `GET` | `/api/events/search` | JWT | No | Filter upcoming events (`name`, `venue`, `category`, `date_from`, `date_to`, `min_price`, `max_price`) |
| `GET` | `/api/events/:id` | JWT | No | Retrieve single event details |
| `POST` | `/api/events` | JWT | Yes | Create a new event |
| `PUT` | `/api/events/:id` | JWT | Yes | Full update of an existing event |
| `DELETE` | `/api/events/:id` | JWT | Yes | Delete event (409 if confirmed bookings exist) |
| `POST` | `/api/events/:id/add-seats` | JWT | Yes | Atomically add seats (`{"seats": 50}`) |
| `POST` | `/api/events/:id/book` | JWT | No | Atomically book tickets (`{"tickets": 2}`) |
| `GET` | `/api/bookings/me` | JWT | No | List current user's bookings (newest first) |
| `POST` | `/api/bookings/:id/cancel` | JWT | No | Cancel own booking before event starts and restore seats |

<details>
<summary>Example Requests &amp; Responses</summary>

- **Register (`POST /api/auth/register`):**
  ```json
  // Request
  { "email": "alice@example.com", "password": "StrongPassword123!", "first_name": "Alice", "last_name": "Smith" }
  // 201 Created
  { "id": 1, "email": "alice@example.com", "first_name": "Alice", "last_name": "Smith", "role": "user" }
  ```
- **Login (`POST /api/auth/login`):**
  ```json
  // Request
  { "email": "alice@example.com", "password": "StrongPassword123!" }
  // 200 OK
  { "access": "<jwt>", "refresh": "<jwt>", "user": { "id": 1, "email": "alice@example.com", "first_name": "Alice", "last_name": "Smith", "role": "user" } }
  ```
- **Search (`GET /api/events/search?name=rock&category=concert&max_price=2000`):** returns matching upcoming events.
- **Book (`POST /api/events/1/book`):**
  ```json
  // Request
  { "tickets": 2 }
  // 201 Created
  { "id": 1, "event": { "id": 1, "event_code": "CONC-001", "name": "Arijit Singh Live in Concert", "venue": "DY Patil Stadium, Mumbai", "category": "concert", "date_time": "2026-12-16T18:00:00Z", "ticket_price": "2499.00" }, "tickets": 2, "total_price": "4998.00", "status": "confirmed", "booked_at": "2026-12-13T13:30:00Z", "cancelled_at": null, "can_cancel": true }
  ```

</details>

---

## Business Rules

1. **Unique Event Code:** Normalized via `strip().upper()` and enforced at both the service layer (`409` `duplicate_event_code`) and database unique constraint (with `IntegrityError` fallback). Updating an event to another event's code is rejected; keeping its own code is allowed.
2. **Strict Ticket Count:** `StrictPositiveIntegerField` rejects floats (even `2.0`), booleans, strings, `null`, `0`, and negatives (`400` `validation_error`). Requests exceeding `seats_available` fail with `400` `insufficient_seats` and leave `seats_available` untouched.
3. **No Past Events:** Creating/updating an event requires `date_time > now`, and booking an event whose `date_time` has passed is rejected with `400` `event_already_started`.
4. **Booking Record & Price Snapshot:** Every booking records `user`, `event`, `tickets`, `total_price` (`event.ticket_price` at booking time × `tickets`), `booked_at`, and `status`. Later price changes do not affect existing bookings.
5. **Cancellation Rules:** Only the booking's owner can cancel, and only before the event starts. Cancelling sets `status="cancelled"`, populates `cancelled_at`, and returns `tickets` to `seats_available`. Double cancellation is rejected with `400` `already_cancelled`.
6. **Concurrency Protection:** `book_tickets`, `cancel_booking`, `add_seats_to_event`, and `delete_event` all run inside `transaction.atomic()` with `select_for_update()` row-level locking on the event (and booking) row so simultaneous requests cannot oversell seats.

---

## Assumptions & Design Decisions

- **Role vs `is_staff`:** `User.role` (`user` / `admin`) drives API authorization via `IsAdmin` (`user.is_admin`), while `is_staff` is reserved solely for Django Admin access.
- **Event Code Normalization:** `event_code` is trimmed and uppercased before uniqueness checks and persistence (`"rock-01"` ≡ `"ROCK-01"`).
- **Free Events Allowed:** `ticket_price >= 0.00` permits free (`₹0`) events.
- **No Pagination:** Event list/search and booking history return unpaginated arrays for dashboard simplicity.
- **Search Scope:** `GET /api/events/search` returns only upcoming events (`date_time > now`).
- **Cross-User Cancel Privacy:** Attempting to cancel another user's booking returns `404 Not Found` rather than `403` so booking IDs are never leaked.
- **Deleting Events with Bookings:** Events with `confirmed` bookings return `409 Conflict` (`"Event has active bookings."`); events with only `cancelled` bookings delete their cancelled booking rows first and return `204`.
- **Frontend Session Storage:** JWT tokens and user profile are stored in `localStorage` so sessions persist across page reloads, with automatic single-flight token refresh on `401`.

---

## Local Setup

### Prerequisites
- Python 3.12+
- Node.js 20+ & npm
- PostgreSQL 16+ installed and running locally

### 1. Database (Local PostgreSQL)

```bash
sudo -u postgres psql -c "CREATE ROLE event_booking WITH LOGIN PASSWORD 'event_booking_pass' CREATEDB;"
sudo -u postgres createdb -O event_booking event_booking
```

Copy `.env.example` to `.env` at the repository root:

```bash
cp .env.example .env
```

### 2. Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

To create an additional admin manually:
```bash
cd backend && .venv/bin/python manage.py createsuperuser
```

### 3. Frontend

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Open `http://localhost:5173`.

---

## Demo Credentials

Seeded idempotently via `python manage.py seed_demo`:

| Role | Email | Password |
| --- | --- | --- |
| **Admin** | `admin@demo.com` | `Admin@12345` |
| **User** | `user@demo.com` | `User@12345` |

---

## Running Tests

### Backend (PostgreSQL)

```bash
cd backend
.venv/bin/pytest --cov=apps --cov-report=term-missing -v
.venv/bin/ruff check .
.venv/bin/ruff format --check .
```

### Frontend (Vitest + RTL + MSW)

```bash
cd frontend
npm test
npm run test:coverage
npm run lint
npm run build
```

---

## Continuous Integration (CI)

GitHub Actions ([.github/workflows/ci.yml](.github/workflows/ci.yml)) runs on every `push` and `pull_request` to `main`:
- **Backend job:** Python 3.12 + PostgreSQL 16 service, `ruff check .`, `ruff format --check .`, and `pytest --cov=apps --cov-report=term-missing --cov-fail-under=90`.
- **Frontend job:** Node 20, `npm ci`, `npm run lint`, `npm run test:coverage`, and `npm run build`.

---

## Screenshots

![Login page](docs/screenshots/01-login.png)
*Login page with inline validation and clean card layout.*

![Register page](docs/screenshots/02-register.png)
*Registration form with automatic login upon account creation.*

![Events dashboard](docs/screenshots/03-events-dashboard.png)
*Upcoming events dashboard displaying ticket-styled cards and INR pricing.*

![Events search and filters](docs/screenshots/04-events-search-filters.png)
*Events filtered by category using the search and filter bar.*

![Booking modal](docs/screenshots/05-booking-modal.png)
*Booking modal with quantity stepper and live total price calculation.*

![Sold-out event card](docs/screenshots/06-sold-out-event.png)
*Sold-out event card showing the disabled "Sold out" button.*

![My Bookings page](docs/screenshots/07-my-bookings.png)
*My Bookings page displaying confirmed and cancelled reservations with status tabs.*

![Cancel confirmation dialog](docs/screenshots/08-cancel-confirm-dialog.png)
*Confirmation dialog before cancelling a booking.*

![Admin console table](docs/screenshots/09-admin-console.png)
*Admin Console events table with Edit, Add seats, and Delete actions.*

![Admin form validation](docs/screenshots/10-admin-form-validation.png)
*Admin Add Event modal showing inline duplicate event code validation error.*

![Mobile events dashboard](docs/screenshots/11-mobile-dashboard.png)
*Responsive mobile view (375px wide) with collapsible filters and hamburger menu.*

---

## Test Report

| Suite | Tests Passed | Coverage | Full Report |
| --- | --- | --- | --- |
| **Backend (`pytest`)** | 152 / 152 | 97.77% (98%) | [backend-test-report.txt](docs/test-report/backend-test-report.txt) |
| **Frontend (`vitest`)** | 28 / 28 | 82.41% stmts / 82.94% lines | [frontend-test-report.txt](docs/test-report/frontend-test-report.txt) |
| **CI Status** | — | Automated on `main` | [![CI](https://github.com/RUSHIKESH-SWAMI/Event-ticket-booking/actions/workflows/ci.yml/badge.svg)](https://github.com/RUSHIKESH-SWAMI/Event-ticket-booking/actions/workflows/ci.yml) |

---

## My AI Usage

- **Tools:**
  - **Google Antigravity** (agentic IDE; model: **Gemini 4 Hydrogen**) for implementation, test authoring, refactoring, UI building, CI setup, and documentation.
  - **Claude** ([claude.ai](https://claude.ai/)) for project planning, architecture/stack decisions, edge-case analysis, and step-by-step prompt design.
- **How They Were Used:**
  - Claude helped plan the architecture, stack choices, domain edge cases, and incremental prompt roadmap.
  - Antigravity handled scaffolding, strict Red → Green → Refactor backend TDD cycles, layered Django services/selectors, React + TypeScript + Tailwind UI components, Vitest + MSW test suites, GitHub Actions CI, and documentation.
  - **What I Did:** Chose the tech stack, reviewed and approved every step, made all key design decisions (`role` vs `is_staff`, `404` on cross-user cancel, `event_code` normalization, local PostgreSQL), tested the app manually in the browser, and controlled commit granularity.
- **Testing & Transparency Note:**
  - The backend was built with strict TDD (Red → Green → Refactor commits); frontend tests were written after the UI features to save time within the deadline.
  - Every AI-assisted commit includes a `Co-authored-by` trailer, and full raw chat exports are stored in `prompts/`.

### Reflection

Using Claude to plan the architecture, business rules and edge cases before writing any code, and then giving Antigravity small, clearly-scoped prompts, let me build a full-stack app with 150+ backend tests in a single day — the planning mattered as much as the code generation. Strict TDD kept the AI honest: because every backend behaviour started as a failing test, I could verify the generated code against the requirements instead of trusting it, and edge cases like strict whole-number ticket counts and concurrent overbooking were caught by design. The AI still needed correction and supervision — it initially formatted the co-author trailer wrongly, hit environment issues (Docker permissions, a GitHub token missing workflow scope), and I had to make the judgement calls on assumptions such as role-based admins and returning 404 for other users' bookings. One trade-off I made consciously was writing the frontend tests after the UI to meet the deadline; next time I would keep TDD for the frontend too, and my main learning is that AI speeds up the "how", but deciding the "what" and "why" is still my responsibility.

---

## Future Improvements

- Server-side pagination on event listing, search, and booking history endpoints.
- Refresh-token rotation with `httpOnly` secure cookies instead of `localStorage`.
- Payment gateway integration (e.g., Stripe/Razorpay) with idempotency keys.
- Waitlist & email/SMS booking confirmation notifications.
- Production deployment with Gunicorn, Nginx, and managed PostgreSQL.
