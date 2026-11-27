-- =====================================================================
-- Flight Reservation System | 04_views_indexes.sql
-- Seat availability, occupancy, index + EXPLAIN, view - sections 4.3, 4.5, 4.6
-- =====================================================================
USE flight_reservation;

-- 4.3 SEAT AVAILABILITY: capacity minus CONFIRMED bookings
SELECT fs.schedule_id, f.flight_number, r.source, r.destination,
       f.seat_capacity,
       COUNT(b.booking_id) AS booked_seats,
       f.seat_capacity - COUNT(b.booking_id) AS available_seats
FROM flight_schedules fs
JOIN flights f ON fs.flight_id = f.flight_id
JOIN routes  r ON f.route_id   = r.route_id
LEFT JOIN bookings b ON fs.schedule_id = b.schedule_id AND b.booking_status = 'CONFIRMED'
GROUP BY fs.schedule_id, f.flight_number, r.source, r.destination, f.seat_capacity
ORDER BY fs.schedule_id;

-- 4.3 OCCUPANCY PERCENTAGE
SELECT fs.schedule_id, f.flight_number,
       COUNT(b.booking_id) AS booked_seats, f.seat_capacity,
       ROUND(COUNT(b.booking_id) * 100.0 / f.seat_capacity, 2) AS occupancy_percentage
FROM flight_schedules fs
JOIN flights f ON fs.flight_id = f.flight_id
LEFT JOIN bookings b ON fs.schedule_id = b.schedule_id AND b.booking_status = 'CONFIRMED'
GROUP BY fs.schedule_id, f.flight_number, f.seat_capacity
ORDER BY occupancy_percentage DESC;

-- 4.5 INDEX + EXPLAIN
EXPLAIN SELECT * FROM bookings WHERE schedule_id = 401 AND booking_status = 'CONFIRMED';
CREATE INDEX idx_schedule_status ON bookings (schedule_id, booking_status);
EXPLAIN SELECT * FROM bookings WHERE schedule_id = 401 AND booking_status = 'CONFIRMED';
SHOW INDEX FROM bookings;

-- 4.6 VIEW
CREATE OR REPLACE VIEW seat_availability AS
SELECT fs.schedule_id, f.flight_number, r.source, r.destination,
       fs.departure_date, f.seat_capacity,
       COUNT(b.booking_id) AS booked_seats,
       f.seat_capacity - COUNT(b.booking_id) AS available_seats
FROM flight_schedules fs
JOIN flights f ON fs.flight_id = f.flight_id
JOIN routes  r ON f.route_id   = r.route_id
LEFT JOIN bookings b ON fs.schedule_id = b.schedule_id AND b.booking_status = 'CONFIRMED'
GROUP BY fs.schedule_id, f.flight_number, r.source, r.destination, fs.departure_date, f.seat_capacity;

SELECT * FROM seat_availability ORDER BY schedule_id;
SHOW FULL TABLES WHERE Table_type = 'VIEW';
