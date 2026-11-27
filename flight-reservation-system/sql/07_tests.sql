-- =====================================================================
-- Flight Reservation System | 07_tests.sql
-- Final verification (4.10) + live demo of the trigger.
-- Flight 306 (schedule 406) has only 4 seats and 3 are already CONFIRMED.
-- =====================================================================
USE flight_reservation;

SHOW FULL TABLES;

SELECT (SELECT COUNT(*) FROM passengers)      AS total_passengers,
       (SELECT COUNT(*) FROM routes)          AS total_routes,
       (SELECT COUNT(*) FROM flights)         AS total_flights,
       (SELECT COUNT(*) FROM flight_schedules) AS total_schedules,
       (SELECT COUNT(*) FROM bookings)        AS total_bookings;

-- The demos run inside a transaction and are rolled back at the end, so the database
-- is left in its clean starting state (you can run this file again and again).
START TRANSACTION;

-- DEMO 1: 4th seat on flight 306 -> allowed (flight becomes full)
INSERT INTO bookings VALUES (515,104,406,'F4','2026-11-14','CONFIRMED');
SELECT schedule_id, seat_capacity, booked_seats, available_seats
FROM seat_availability WHERE schedule_id = 406;

-- DEMO 2: 5th seat -> REFUSED by the trigger. Expect:
--         ERROR 1644 (45000): Flight is fully booked!
-- (Run this line by itself in the viva; it stops a script on error.)
-- INSERT INTO bookings VALUES (516,105,406,'F5','2026-11-14','CONFIRMED');

-- DEMO 3: a PENDING booking is still allowed on a full flight
INSERT INTO bookings VALUES (516,105,406,'F5','2026-11-14','PENDING');

-- DEMO 4: but confirming it afterwards is refused by the UPDATE trigger:
-- UPDATE bookings SET booking_status = 'CONFIRMED' WHERE booking_id = 516;

ROLLBACK;
SELECT COUNT(*) AS bookings_after_rollback FROM bookings;   -- back to 14
