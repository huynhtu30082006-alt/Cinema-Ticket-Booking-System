# Cinema Ticket Booking System

**Topic 1 – Database Concurrency Control**

---

## 1. Cover Page

| Item | Details |
| --- | --- |
| Project title | Cinema Ticket Booking System |
| Topic | Database Concurrency Control |
| Course | Database Management System (Hệ quản trị cơ sở dữ liệu) |
| Class | 011968116202 – HKI2627 – IEC_CNTT |
| Instructor | Nguyễn Viết Cường |
| Submission date | 15/12/2026 |

### Team Members

| No. | Full Name | Student ID | Role |
| --- | --- | --- | --- |
| 1 | Nguyễn Hữu Tài | 060206005936 | Project Setup / Backend Support |
| 2 | Nguyễn Văn Tấn Tài | 066206006392 | Database |
| 3 | Nguyễn Quốc Thắng | 052206013114 | Backend (Auth & Catalog) |
| 4 | Huỳnh Thanh Tú | 054206000112 | Team Leader & Booking |
| 5 | Trương Hồ Anh Thư | 056306012648 | Frontend |
| 6 | Trần Văn Linh | 068206000050 | Testing |
| 7 | Nguyễn Thái Tuấn | 079206010011 | Report & Slides |

---

## 2. Introduction

### 2.1 Background

Online ticket booking systems must serve many users at the same time. In a cinema, many customers may try to reserve seats for the same showtime within a few seconds, especially for popular movies. When the system handles these requests incorrectly, it can produce inconsistent data and a poor user experience.

### 2.2 Problem Statement

The main risk in a booking system is _double booking_: two or more users successfully reserving the same seat for the same showtime. It happens when concurrent requests read the seat as available before any of them has saved its booking. Without proper concurrency control, each request can pass the availability check and create its own booking. This project addresses the problem using database transactions and row-level locking.

### 2.3 Objectives

The objectives of this project are to:

- Design a relational database for movies, showtimes, seats, users and bookings.
- Allow users to view available seats and submit seat booking requests.
- Apply database transactions and row-level locking (`SELECT FOR UPDATE`) to handle concurrent requests for the same seat.
- Guarantee that each seat in a showtime has at most one confirmed booking.
- Run concurrency tests and keep evidence: request results, database records and screenshots.

### 2.4 Scope

The system is a minimal MVP built with Django and PostgreSQL over three days. It includes login or demo accounts, movie and showtime listings, a seat map, seat booking and concurrency testing. Online payment, email/SMS notifications, refunds, loyalty points and native mobile apps are out of scope.

---

## 3. Requirements Analysis

### 3.1 Functional Requirements

| ID | Requirement |
| --- | --- |
| FR1 | Users can log in and log out with a username and password (or a demo account). |
| FR2 | Users can view the list of movies. |
| FR3 | Users can view the showtimes of a selected movie. |
| FR4 | Users can view the seat map of a showtime, with each seat shown as Available or Booked. |
| FR5 | A logged-in user can submit a booking request for an available seat. |
| FR6 | The system confirms a successful booking and shows a clear message when a seat is no longer available. |
| FR7 | For one seat in one showtime, the system never keeps more than one confirmed booking, even when several requests arrive at the same time. |

### 3.2 Non-Functional Requirements

| Requirement | Description |
| --- | --- |
| Data consistency | Creating a booking and marking the seat as booked happen in one transaction; no partial data is stored. |
| Correctness under concurrency | Concurrent requests for the same seat must produce exactly one successful booking. |
| Security | Passwords are handled by Django authentication and hashing; secrets and credentials are kept in environment variables, not in the repository. |
| Simplicity | A simple Bootstrap interface; priority is given to booking correctness over visual design. |

### 3.3 Out of Scope

Online payment, email/SMS notifications, refunds and ticket changes, loyalty points, multi-cinema management and native mobile apps are not part of this 3-day MVP.

---

## 4. System Design

### 4.1 Architecture

The system is a Django web application that follows the Model-Template-View pattern. The server renders HTML pages with Django Templates and Bootstrap 5, and stores all data in PostgreSQL through the Django ORM. The project is split into independent Django apps, each with its own routes in `<app>/urls.py`.

```mermaid
flowchart LR
    B[Browser] --> U[config: URL routing]
    U --> A[accounts]
    U --> M[movies]
    U --> S[showtimes]
    U --> K[bookings]
    A --> D[(PostgreSQL)]
    M --> D
    S --> D
    K --> D
    A --> T[templates + static]
    M --> T
    S --> T
    K --> T
```

| Module | Responsibility |
| --- | --- |
| `accounts` | User authentication (login/logout). |
| `movies` | Movie catalog. |
| `showtimes` | Showtimes, seats and ShowSeat availability. |
| `bookings` | Transactional booking and row-level locking. |
| `config` | Project settings and root URL routing. |
| `templates`, `static` | Shared Bootstrap 5 layout, pages and static assets. |
| `tests` | Functional booking tests and concurrent double-booking tests. |

### 4.2 Use Case Diagram

**Actors**

| Actor | Description |
| --- | --- |
| User | A customer who browses movies and books seats. Must log in to book. |
| Administrator | Prepares the data (movies, rooms, seats, showtimes) through Django admin or seed data. Not part of the booking flow. |

**Use cases**

| ID | Use case | Actor | Description |
| --- | --- | --- | --- |
| UC1 | Log in / Log out | User | Authenticate with username and password. |
| UC2 | View movies | User | See the list of movies. |
| UC3 | View showtimes | User | See the showtimes of a selected movie. |
| UC4 | View seat map | User | See each seat of a showtime as Available or Booked. |
| UC5 | Book a seat | User | Submit a booking request for an available seat. Requires UC1. |
| UC6 | Manage movies, showtimes and seats | Administrator | Create and maintain the data used by the system. |

UC5 includes a check of seat availability, which is done inside a transaction with a row lock (Section 5.2). If the seat is already booked, the request is rejected.

```mermaid
flowchart LR
    U([User])
    A([Administrator])
    U --- UC1(UC1 Log in / Log out)
    U --- UC2(UC2 View movies)
    U --- UC3(UC3 View showtimes)
    U --- UC4(UC4 View seat map)
    U --- UC5(UC5 Book a seat)
    UC5 -. includes .-> CHK(Check availability with row lock)
    UC5 -. requires .-> UC1
    A --- UC6(UC6 Manage movies, showtimes, seats)
```

### 4.3 ERD and Database Schema

![Entity Relationship Diagram](images/erd.png)

_Figure 1. Entity Relationship Diagram. UK1: composite unique key (columns with the same label in one table). UK\*: unique only when status = CONFIRMED._

The database has seven entities.

| Entity | Description | Main fields |
| --- | --- | --- |
| Movie | Movie information. | `id`, `title` (unique), `description`, `duration` |
| Room | A screening room. | `id`, `name` (unique) |
| Seat | A fixed physical seat in one room (A01, A02, ...). | `id`, `room_id`, `seat_number`, `seat_type` |
| Showtime | A screening: one movie, in one room, at one start time. | `id`, `movie_id`, `room_id`, `start_time` |
| ShowSeat | A seat in one specific showtime, with its status and price. | `id`, `showtime_id`, `seat_id`, `status` (AVAILABLE/BOOKED), `price` |
| User | A user account (Django authentication). | `id`, `username` (unique), `password` (hashed) |
| Booking | One booking attempt for a ShowSeat. | `id`, `user_id`, `showseat_id`, `booking_time`, `status` (CONFIRMED/CANCELLED) |

**Relationships**

- One movie has many showtimes.
- One room has many seats and many showtimes.
- One showtime has many ShowSeat rows, and one seat appears in many showtimes (through ShowSeat).
- One user has many bookings.
- One ShowSeat can have many bookings (a seat can be cancelled and booked again), but at most one of them is CONFIRMED.

**Why ShowSeat is needed.** Seat A05 may be booked for the 10:00 showtime and still be free for the 14:00 showtime. Availability therefore belongs to the pair (showtime, seat), not to the seat itself.

---

## 5. Database Concurrency Control

### 5.1 Transactions and Row-Level Locking

**The problem.** If two requests read the same seat as AVAILABLE before either one saves its booking, both pass the check and both create a booking. This is a race condition and results in double booking.

**Transaction.** In Django, `transaction.atomic()` groups several database operations into one unit. Either all of them are committed, or all are rolled back when an error occurs. Creating the booking and marking the seat as BOOKED must be in the same transaction.

**Row-level lock.** `select_for_update()` makes PostgreSQL run `SELECT ... FOR UPDATE`. The selected ShowSeat row is locked until the transaction ends. Another transaction that tries to lock the same row must wait. After the first transaction commits, the waiting transaction reads the updated status (BOOKED) and rejects the booking. Requests for different seats lock different rows, so they do not block each other.

**Why PostgreSQL.** SQLite does not support row-level `SELECT FOR UPDATE` in the same way, so it cannot demonstrate this behavior. The final demo and all concurrency tests therefore run on PostgreSQL.

### 5.2 Booking Algorithm

1. The user selects a ShowSeat and submits a booking request.
2. The backend starts a transaction with `transaction.atomic()`.
3. The backend loads the ShowSeat with `select_for_update()`, which locks the row.
4. If the status is not AVAILABLE, the request is rejected and no booking is created.
5. If the status is AVAILABLE, the backend creates a Booking with status CONFIRMED and updates the ShowSeat to BOOKED, in the same transaction.
6. The transaction commits. Any request that was waiting for the lock continues, reads the new status and is rejected.

The following simplified code illustrates the core logic:

```python
from django.db import transaction
from django.core.exceptions import ValidationError

def book_seat(user, showseat_id):
    with transaction.atomic():
        seat = ShowSeat.objects.select_for_update().get(id=showseat_id)

        if seat.status != "AVAILABLE":
            raise ValidationError("Seat already booked")

        booking = Booking.objects.create(
            user=user, showseat=seat, status="CONFIRMED"
        )
        seat.status = "BOOKED"
        seat.save(update_fields=["status"])
        return booking
```

The seat status must never be checked outside the transaction and updated afterwards, because another request could change it in between. The real implementation is described in Section 6.3.

**Expected result.** When User A and User B request the same seat at almost the same time, one transaction obtains the lock first and creates the booking. The other transaction waits, then finds the seat already BOOKED and is rejected. The database contains exactly one CONFIRMED booking for that seat.

### 5.3 Data Constraints

Besides the row lock, the schema enforces rules in the database itself. These constraints protect the data even if application code contains a mistake.

| Constraint | Table | Purpose |
| --- | --- | --- |
| Unique `title` | Movie | No two movies with the same title. |
| Unique `name` | Room | No two rooms with the same name. |
| Unique `username` | User | No two accounts with the same username. |
| Unique (`room_id`, `start_time`) | Showtime | A room cannot have two showtimes starting at the same time. |
| Unique (`room_id`, `seat_number`) | Seat | A room cannot have two seats with the same number. |
| Unique (`showtime_id`, `seat_id`) | ShowSeat | A seat has only one row per showtime. |
| Check `status` in (AVAILABLE, BOOKED); check `price >= 0` | ShowSeat | Only valid statuses and non-negative prices. |
| Unique `showseat_id` **where** `status = 'CONFIRMED'` | Booking | A ShowSeat cannot have two confirmed bookings. |
| Check `status` in (CONFIRMED, CANCELLED) | Booking | Only valid booking statuses. |

**Second line of defense.** The partial unique index on Booking applies only to rows whose status is CONFIRMED, so cancelled bookings do not block a new booking for the same seat. The booking algorithm in Section 5.2 prevents double booking by locking the ShowSeat row. If that logic ever failed, this index would still make the database reject a second confirmed booking for the same ShowSeat.

**Known limitation.** The database itself does not check that the seat of a ShowSeat belongs to the same room as the showtime. This rule is validated in the application, in `ShowSeat.clean()`, and the seed script creates ShowSeat rows only from the seats of the showtime's room. The CANCELLED status is part of the schema, but cancelling or changing tickets is not implemented in the MVP.

---

## 6. Implementation

### 6.1 Technology Stack

| Layer | Technology |
| --- | --- |
| Backend | Python 3.10+, Django 5.2 |
| Database | PostgreSQL 14+ (`psycopg2-binary`) |
| Frontend | Django Templates, Bootstrap 5 |
| Concurrency test | Python `threading` (`Barrier`) and HTTP requests (`requests`) |
| Version control | Git, GitHub (Issues, branches, Pull Requests) |

### 6.2 Models

The data model is implemented with the Django ORM (Django 5.2). Each model maps to one entity of the ERD in Section 4.3, and the constraints of Section 5.3 are declared in the models' `Meta` classes, so migrations create them in PostgreSQL.

| App | Models | Notes |
| --- | --- | --- |
| `movies` | `Movie` | `title` is unique; `duration` is stored in minutes. |
| `showtimes` | `Room`, `Seat`, `Showtime`, `ShowSeat` | `Seat` has a type (STANDARD or VIP); `ShowSeat` has a status (AVAILABLE or BOOKED) and a price. |
| `bookings` | `Booking` | Status is CONFIRMED or CANCELLED; references the user and the ShowSeat. |
| Django `auth` | `User` | Built-in user model with password hashing. |

All foreign keys use `on_delete=PROTECT`, so referenced data cannot be deleted by accident. The most important declarations are the unique constraint on ShowSeat and the partial unique constraint on Booking:

```python
class ShowSeat(models.Model):
    ...
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["showtime", "seat"], name="uniq_showtime_seat"
            ),
            ...
        ]

class Booking(models.Model):
    ...
    class Meta:
        constraints = [
            # At most one CONFIRMED booking per ShowSeat
            models.UniqueConstraint(
                fields=["showseat"],
                condition=Q(status="CONFIRMED"),
                name="uniq_confirmed_booking_per_showseat",
            ),
            ...
        ]
```

`ShowSeat.clean()` also rejects a seat that does not belong to the showtime's room.

### 6.3 Booking Service

The booking logic is in `bookings/services.py`, in the function `book_seat(user, showseat_id)`, and is exposed to the frontend by the endpoint `POST /bookings/api/book/`.

```python
def book_seat(user, showseat_id):
    try:
        with transaction.atomic():
            try:
                # Lock the seat row: other requests wait here
                showseat = ShowSeat.objects.select_for_update().get(pk=showseat_id)
            except ShowSeat.DoesNotExist:
                raise SeatNotFound() from None

            # Check AFTER the lock has been acquired
            if showseat.status != ShowSeat.Status.AVAILABLE:
                raise SeatAlreadyBooked()

            booking = Booking.objects.create(
                user=user, showseat=showseat, status=Booking.Status.CONFIRMED
            )
            showseat.status = ShowSeat.Status.BOOKED
            showseat.save(update_fields=["status"])
            return booking
    except BookingError:
        raise
    except IntegrityError:
        raise SeatAlreadyBooked() from None
    except DatabaseError:
        raise BookingDatabaseError() from None
```

The status check happens only after the lock is held, and the booking and the seat update are in the same transaction. If the database rejects a second confirmed booking (`IntegrityError`), the service reports it as `SeatAlreadyBooked`, so the partial unique index of Section 5.3 acts as a safety net.

**Error handling.** Each failure is a specific exception that the API turns into an HTTP response:

| Situation | Exception | HTTP status |
| --- | --- | --- |
| Booking created | (none) | 201 Created |
| User not logged in | (checked in the view) | 401 Unauthorized |
| `showseat_id` missing or not a positive integer | (checked in the view) | 400 Bad Request |
| ShowSeat does not exist | `SeatNotFound` | 404 Not Found |
| Seat already booked | `SeatAlreadyBooked` | 409 Conflict |
| Database error | `BookingDatabaseError` | 503 Service Unavailable |

The endpoint accepts `showseat_id` as JSON or as form data and returns a JSON body with `success`, an error code and a message.

### 6.4 User Interface

The interface uses Django Templates, Bootstrap 5 and a small JavaScript file (`static/js/booking.js`).

| Page | URL | Description |
| --- | --- | --- |
| Home | `/` | Entry page. |
| Login / Register | `/accounts/login/`, `/accounts/register/` | Sign in or create an account. |
| Movie list and detail | `/movies/`, `/movies/<id>/` | Browse movies and their showtimes. |
| Showtime list | `/showtimes/` | Upcoming showtimes. |
| Seat map and booking | `/showtimes/<id>/` | Seat map grouped by rows. |

On the seat map, seats are drawn by type and status: Standard, VIP, Booked (disabled) and Selected. The page shows how many seats are available, the selected seat and its price. A logged-in user selects a seat and presses **Confirm Booking**; guests see a **Login to book** button instead. The script sends the request to the booking API and shows the result:

- **201:** "Booking Success!" and the seat becomes Booked.
- **409:** "Seat Already Booked. Please choose another seat."
- **401:** "Please log in again."

After every attempt the page reloads the seat statuses from `GET /showtimes/api/<id>/seats/`, so a user quickly sees the seats taken by others.

![Home page](images/ui-home.png)

_Figure 4. Home page._

![Login page](images/ui-login.png)

_Figure 5. Login page._

![Movie list](images/ui-movie-list.png)

_Figure 6. Movie list._

![Movie detail with showtimes](images/ui-movie-detail.png)

_Figure 7. Movie detail page with the available showtimes._

![Seat map](images/ui-seat-map.png)

_Figure 8. Seat map of a showtime: 37 of 40 seats are available; Standard seats are green, VIP seats are yellow and booked seats are grey._

![Two users on the same showtime](images/ui-two-users.png)

_Figure 9. Two users logged in at the same time, in separate browser windows, viewing the seat map of the same showtime. This is the setup for the double-booking scenario._

![Successful booking](images/ui-booking-success.png)

_Figure 10. A successful booking: the message "Booking Success!" is shown and the available seat count drops (35 of 40 seats available)._

![Rejected booking](images/ui-booking-rejected.png)

_Figure 11. A user who tries to book a seat that was just taken by another user sees "Seat Already Booked. Please choose another seat." The seat map is refreshed and shows the seat as Booked._

### 6.5 Sample Data and Demo Script

The management command `python manage.py seed_data` creates demo data and is safe to run more than once: one room with 40 seats (rows A to E, 8 seats each; rows D and E are VIP), two movies, three showtimes for the next day with a ShowSeat row for every seat, and two demo users. Prices are 70,000 VND for Standard seats and 100,000 VND for VIP seats.

The script `tests/demo_concurrent_booking.py` is used for the live demo. While the server is running, it logs in several users, waits at a `threading.Barrier` so that all requests start together, and sends the booking request for the same available seat over HTTP. It prints the status of each request and the number of successful and rejected bookings.

---

## 7. Testing and Results

### 7.1 Test Environment

| Item | Details |
| --- | --- |
| Operating system | Windows (PowerShell) |
| Backend | Python 3.10+, Django 5.2 (as specified in the project README) |
| Database | PostgreSQL (managed with pgAdmin 4) |
| Test runner | Django test runner, with Python `threading` for concurrent requests |
| Test database | `test_cinema_booking`, created and removed automatically by Django |
| Test files | `tests/test_booking.py` (functional), `tests/test_concurrency.py` (concurrency) |

### 7.2 Test Cases

| Test ID | Scenario | Expected Result | Priority | Actual Result |
| --- | --- | --- | --- | --- |
| TC01 | Book an AVAILABLE seat | Booking succeeds; seat becomes BOOKED | Must | **Pass.** A CONFIRMED Booking is created and the ShowSeat is updated to BOOKED. |
| TC02 | Book an already BOOKED seat | Request rejected; no new booking | Must | **Pass.** The duplicate is blocked, `SeatAlreadyBooked` is raised and exactly one CONFIRMED booking remains. |
| TC03 | Two users book the same seat concurrently | Only one request succeeds | Critical | **Pass.** One user succeeds (OK), the other is rejected (`SeatAlreadyBooked`); no double booking. |
| TC04 | Many requests for the same seat | At most one CONFIRMED booking | Critical | **Pass.** Only one of six users succeeds; the other five receive `SeatAlreadyBooked`. |
| TC05 | Two users book two different seats | Both can succeed | Should | **Pass.** Both users succeed and both seats become BOOKED. |
| TC06 | Error in the middle of a transaction | Rollback; no partial data | Should | **Pass.** Clean rollback: the seat stays AVAILABLE and no stray Booking is left. |

### 7.3 Concurrency Test Evidence

The functional and concurrency tests were run together with:

```
python manage.py test tests.test_booking tests.test_concurrency -v 2
```

Django found 8 tests (the six test cases plus an API login/JSON test and a home page smoke test). All 8 passed: `Ran 8 tests in 12.308s` followed by `OK`.

![Test run output](images/test-run.png)

_Figure 2. Output of the functional and concurrency tests._

The concurrent tests start their requests at the same time and record the outcome of each one:

| Test | Concurrent requests | Successful | Rejected (`SeatAlreadyBooked`) |
| --- | --- | --- | --- |
| TC03 | 2 users, same seat | 1 | 1 |
| TC04 | 6 users, same seat | 1 | 5 |
| TC05 | 2 users, different seats | 2 | 0 |

In TC03 and TC04, exactly one request obtains the row lock and books the seat; the others wait, read the updated status and are rejected. In TC05, requests for different seats lock different rows and both succeed, so the lock does not block unrelated bookings.

### 7.4 Database Verification

Two SQL queries were run in pgAdmin on the `cinema_booking` database. Both are expected to return 0 rows.

```sql
-- Expect 0 rows: double-booked seats
SELECT showseat_id, COUNT(*) FROM bookings_booking
WHERE status = 'CONFIRMED' GROUP BY showseat_id HAVING COUNT(*) > 1;

-- Expect 0 rows: ShowSeat status out of sync with Booking
SELECT ss.id, ss.status, b.id AS booking_id
FROM showtimes_showseat ss
LEFT JOIN bookings_booking b ON b.showseat_id = ss.id AND b.status = 'CONFIRMED'
WHERE (ss.status = 'BOOKED') <> (b.id IS NOT NULL);
```

The first query looks for a ShowSeat with more than one CONFIRMED booking. The second checks that a seat is BOOKED exactly when it has one CONFIRMED booking. The output shows `Total rows: 0`, so no double booking and no inconsistency was found.

![Database verification in pgAdmin](images/db-verification.png)

_Figure 3. Verification queries in pgAdmin, returning 0 rows._

---

## 8. Conclusion

### 8.1 Achievements

- The team built a working cinema ticket booking web application with Django and PostgreSQL: login and registration, movie and showtime pages, a seat map and seat booking.
- Double booking is prevented by two layers: a transaction with a row-level lock (`transaction.atomic()` and `select_for_update()`), and a partial unique index that allows only one CONFIRMED booking per ShowSeat.
- All eight automated tests passed on PostgreSQL, including the six planned test cases. With concurrent requests for the same seat, exactly one request succeeded and the others were rejected with `SeatAlreadyBooked` (TC03 and TC04), while bookings for different seats both succeeded (TC05).
- The verification queries in pgAdmin found no seat with more than one confirmed booking and no ShowSeat whose status disagrees with its bookings.

### 8.2 Limitations

- Cancelling or changing tickets is not implemented, although the CANCELLED status exists in the schema.
- A seat is booked immediately; there is no temporary hold, payment step or timeout.
- The database does not enforce that a ShowSeat's seat belongs to the showtime's room; this is checked only in application code and seed data.
- The tests ran on a single machine with a small number of concurrent users, so they do not measure performance under heavy load.
- The system models one cinema with one room in the sample data.

### 8.3 Future Improvements

- Add ticket cancellation and rebooking.
- Add a temporary seat hold with an expiry time, followed by a payment step.
- Enforce the room-consistency rule in the database.
- Add email notifications and an administrator dashboard.
- Run load tests with many more concurrent users.

---

## 9. References

1. Django Software Foundation. _Database transactions_. https://docs.djangoproject.com/en/5.2/topics/db/transactions/
2. Django Software Foundation. _QuerySet API reference: `select_for_update()`_. https://docs.djangoproject.com/en/5.2/ref/models/querysets/#select-for-update
3. Django Software Foundation. _Constraints reference_. https://docs.djangoproject.com/en/5.2/ref/models/constraints/
4. PostgreSQL Global Development Group. _Explicit Locking_. https://www.postgresql.org/docs/current/explicit-locking.html
5. PostgreSQL Global Development Group. _Transaction Isolation_. https://www.postgresql.org/docs/current/transaction-iso.html
6. PostgreSQL Global Development Group. _Partial Indexes_. https://www.postgresql.org/docs/current/indexes-partial.html
