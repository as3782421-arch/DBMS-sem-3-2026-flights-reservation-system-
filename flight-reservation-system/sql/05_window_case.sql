-- =====================================================================
-- Flight Reservation System | 05_window_case.sql
-- Window functions (4.7) and CASE priority (4.9)
-- =====================================================================
USE flight_reservation;

-- ROW_NUMBER: number every booking
SELECT booking_id, passenger_id, seat_number, booking_status,
       ROW_NUMBER() OVER (ORDER BY booking_id) AS row_num
FROM bookings;

-- RANK: passengers ranked by number of bookings (ties share a rank)
SELECT passenger_id, COUNT(*) AS total_bookings,
       RANK() OVER (ORDER BY COUNT(*) DESC) AS passenger_rank
FROM bookings
GROUP BY passenger_id
ORDER BY passenger_rank, passenger_id;

-- LAG: look at the previous booking's date
SELECT booking_id, booking_date,
       LAG(booking_date) OVER (ORDER BY booking_date, booking_id) AS previous_booking_date
FROM bookings;

-- 4.9 CASE: priority by loyalty tier
SELECT passenger_id, passenger_name, loyalty_tier,
       CASE loyalty_tier
            WHEN 'PLATINUM' THEN 1
            WHEN 'GOLD'     THEN 2
            WHEN 'SILVER'   THEN 3
            ELSE 4
       END AS priority_rank
FROM passengers
ORDER BY priority_rank, passenger_id;
