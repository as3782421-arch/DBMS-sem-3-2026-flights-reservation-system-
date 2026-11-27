# Flight Reservation System (MySQL 8.0)

A relational database project that manages passengers, routes, flights, flight schedules and bookings,
and prevents overbooking with triggers. Built for the DBMS course (B.Tech CSE - Data Science).

**Author:** YOUR NAME &nbsp;|&nbsp; **Roll No:** YOUR ROLL NO &nbsp;|&nbsp; **Submitted to:** TEACHER NAME

## What is inside

| Path | Purpose |
|---|---|
| `sql/01_schema.sql` | Creates database + 5 tables (PK, FK, CHECK, UNIQUE) |
| `sql/02_sample_data.sql` | 10 passengers, 8 routes, 8 flights, 10 schedules, 14 bookings |
| `sql/03_queries.sql` | WHERE, ORDER BY, COUNT, GROUP BY, JOINs, booking cancellation |
| `sql/04_views_indexes.sql` | Seat availability, occupancy %, index + EXPLAIN, `seat_availability` view |
| `sql/05_window_case.sql` | ROW_NUMBER, RANK, LAG, CASE priority |
| `sql/06_triggers.sql` | `prevent_overbooking` (INSERT) and `prevent_overbooking_update` (UPDATE) |
| `sql/07_tests.sql` | Verification + trigger demo |
| `sql/00_run_all.sql` | Runs 01 to 07 in order |
| `docs/er_diagram.png` | ER diagram |

## How to run (A to Z)

**Requirements:** MySQL Server 8.0 and the `mysql` command-line client. On Windows, add MySQL's `bin` folder (for example `C:\Program Files\MySQL\MySQL Server 8.0\bin`) to your PATH so that `mysql` works in Command Prompt.

1. Download / clone this repository and open a terminal in the project folder.
2. Run everything in one go:
   - **Windows:** double-click `run.bat` (or in Command Prompt: `run.bat`)
   - **Linux/macOS:** `./run.sh`
   - **Manually:** `cd sql` then `mysql -u root -p < 00_run_all.sql`
3. Enter your MySQL root password when asked. You will see every table of results printed.
4. To explore afterwards:
   ```sql
   mysql -u root -p
   USE flight_reservation;
   SELECT * FROM seat_availability;
   ```
   Re-running `01_schema.sql` drops and recreates the database, so you can always reset to a clean state.

### Run one file at a time (useful in a viva)
```
mysql> source sql/01_schema.sql
mysql> source sql/02_sample_data.sql
mysql> source sql/03_queries.sql
...
```
(From inside the `sql` folder, or give the full path.)

### Trigger demo (shows overbooking protection)
Flight 6E606 (schedule 406) has only **4 seats**; 3 are already confirmed.
```sql
USE flight_reservation;
INSERT INTO bookings VALUES (515,104,406,'F4','2026-11-14','CONFIRMED');   -- OK, flight now full
INSERT INTO bookings VALUES (517,106,406,'F5','2026-11-14','CONFIRMED');   -- ERROR 1644: Flight is fully booked!
```

## ER diagram
![ER diagram](docs/er_diagram.png)

## Known limitation
Because of `UNIQUE (schedule_id, seat_number)`, the seat of a CANCELLED booking cannot be given to a new booking row (re-use the row or delete it instead).

## Design notes
- **Available seats are calculated, not stored** (`seat_availability` view) so they can never go stale.
- `UNIQUE (schedule_id, seat_number)` stops two people holding the same seat.
- `CHECK` constraints restrict status and tier values to valid ones.
- Triggers guard both new bookings and later confirmation of PENDING bookings.

## Possible future work
Online booking front-end, payment integration, passenger login, email/SMS notifications, admin dashboard, ticket generation.
