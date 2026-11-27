-- =====================================================================
-- Flight Reservation System | 03_queries.sql
-- Basic queries, JOINs, cancellation (UPDATE) - section 4.1 to 4.4
-- =====================================================================
USE flight_reservation;

-- 4.1 BASIC QUERIES ----------------------------------------------------
-- Q1 WHERE: only GOLD passengers
SELECT * FROM passengers WHERE loyalty_tier = 'GOLD';

-- Q2 ORDER BY: longest routes first
SELECT * FROM routes ORDER BY distance DESC;

-- Q3 WHERE on selected columns: big aircraft only
SELECT flight_number, seat_capacity FROM flights WHERE seat_capacity >= 180;

-- Q4 COUNT: how many passengers
SELECT COUNT(*) AS total_passengers FROM passengers;

-- Q5 GROUP BY: passengers per loyalty tier
SELECT loyalty_tier, COUNT(*) AS passengers
FROM passengers GROUP BY loyalty_tier ORDER BY passengers DESC;

-- 4.2 JOINS --------------------------------------------------------------
-- Q6 passenger + booking
SELECT p.passenger_name, b.booking_id, b.seat_number, b.booking_status
FROM passengers p
INNER JOIN bookings b ON p.passenger_id = b.passenger_id
ORDER BY b.booking_id;

-- Q7 flight + route
SELECT f.flight_number, r.source, r.destination, f.seat_capacity
FROM flights f
INNER JOIN routes r ON f.route_id = r.route_id;

-- Q8 complete booking details (5-table join)
SELECT p.passenger_name, f.flight_number, r.source, r.destination,
       fs.departure_date, fs.departure_time, b.seat_number, b.booking_status
FROM bookings b
INNER JOIN passengers p       ON b.passenger_id = p.passenger_id
INNER JOIN flight_schedules fs ON b.schedule_id  = fs.schedule_id
INNER JOIN flights f          ON fs.flight_id    = f.flight_id
INNER JOIN routes r           ON f.route_id      = r.route_id
ORDER BY fs.departure_date, b.booking_id;

-- Q9 LEFT JOIN: passengers who have never booked (none in sample data -> empty)
SELECT p.passenger_id, p.passenger_name
FROM passengers p LEFT JOIN bookings b ON p.passenger_id = b.passenger_id
WHERE b.booking_id IS NULL;

-- 4.4 CANCELLATION (UPDATE) ----------------------------------------------
-- Cancel booking 502, then show the result
UPDATE bookings SET booking_status = 'CANCELLED' WHERE booking_id = 502;
SELECT booking_id, passenger_id, seat_number, booking_status FROM bookings ORDER BY booking_id;
