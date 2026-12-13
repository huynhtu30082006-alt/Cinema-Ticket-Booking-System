# Cinema Ticket Booking System

**Topic 1 — Database Concurrency Control**

A minimal cinema ticket booking web application built with Django and PostgreSQL. The primary goal is to prevent double booking when multiple users attempt to reserve the same seat for the same showtime concurrently, using database transactions (`transaction.atomic()`) and row-level locking (`SELECT ... FOR UPDATE`).

## Tech Stack

- **Backend:** Python 3.10+, Django 5.2
- **Database:** PostgreSQL (`psycopg2-binary`)
- **Frontend:** Django Templates + Bootstrap 5
- **Concurrency Testing:** Python `threading` (`Barrier`) + HTTP requests (`requests`)

> **Note:** SQLite is intentionally not used because it does not demonstrate PostgreSQL row-level `SELECT FOR UPDATE` locking behavior.

## Project Structure

```text
Cinema-Ticket-Booking-System/
├── accounts/          # User authentication (login/logout)
├── movies/            # Movie catalog
├── showtimes/         # Showtimes, seats, and ShowSeat availability
├── bookings/          # Transactional booking & row-level locking
├── config/            # Django project settings and root URL routing
├── templates/         # Shared base layout (Bootstrap 5) and page templates
├── static/            # Static CSS/JS assets
├── tests/
│   ├── test_booking.py       # Functional booking tests
│   └── test_concurrency.py   # Concurrent double-booking tests
├── .env.example       # Environment variable template (copy to .env)
├── .gitignore
├── manage.py
├── requirements.txt
└── README.md
```

## Prerequisites

- Python 3.10 or higher
- PostgreSQL 14 or higher (running locally)
- Git

## Setup Instructions

### 1. Clone the repository

```powershell
git clone https://github.com/huynhtu30082006-alt/Cinema-Ticket-Booking-System.git
cd Cinema-Ticket-Booking-System
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Create the PostgreSQL database

Open `psql` (or pgAdmin) and create the database:

```sql
CREATE DATABASE cinema_booking;
```

### 5. Configure environment variables

Copy `.env.example` to `.env` and fill in your local PostgreSQL credentials and a secret key:

**Windows (PowerShell):**

```powershell
copy .env.example .env
```

**macOS / Linux:**

```bash
cp .env.example .env
```

Generate a random `DJANGO_SECRET_KEY` (optional for local dev, required when `DJANGO_DEBUG=False`):

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Edit `.env`:

```env
DJANGO_SECRET_KEY=your-generated-secret-key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=cinema_booking
DB_USER=postgres
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432
```

> **Security:** Never commit `.env`, database passwords, or secret keys.

### 6. Run migrations & seed data

```powershell
python manage.py migrate
```

*(Once sample data fixtures or a management command are added by the Database module, load them here.)*

Optional — create an admin account:

```powershell
python manage.py createsuperuser
```

### 7. Start the development server

```powershell
python manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your browser.

## Running Tests

Run the test suite (requires PostgreSQL for database/concurrency tests):

```powershell
python manage.py test
```

Run only the setup smoke test (no DB required):

```powershell
python manage.py test tests.test_booking.ProjectSetupSmokeTest
```

## Git Workflow

- `main`: stable branch for checkpoints/submissions.
- `develop`: daily integration branch.
- Create one branch per issue from `develop` (e.g., `feature/database-schema`, `feature/booking-concurrency`, `test/booking-concurrency`).
- Open a Pull Request into `develop` (never commit directly to `main` or `develop` after branch protection is enabled).
- Keep your app routes inside your own `<app>/urls.py` to avoid merge conflicts in `config/urls.py`.

## Team Roles

| # | Member | Role | Module / Focus |
|---|--------|------|----------------|
| 1 | Nguyễn Hữu Tài | Project Setup / Backend Support | Django skeleton, environment, integration |
| 2 | Nguyễn Văn Tấn Tài | Database | ERD, PostgreSQL schema, models, migrations, seed data |
| 3 | Nguyễn Quốc Thắng | Backend (Auth & Catalog) | Authentication, movies, showtimes |
| 4 | Huỳnh Thanh Tú | Team Leader & Booking | Booking service/API, `transaction.atomic()`, `select_for_update()` |
| 5 | Trương Hồ Anh Thư | Frontend | Movie/showtime pages, seat map UI, booking feedback |
| 6 | Trần Văn Linh | Testing | Functional & concurrent tests (`TC01`–`TC06`), DB verification |
| 7 | Nguyễn Thái Tuấn | Report & Slides | English report, presentation slides, demo script |
