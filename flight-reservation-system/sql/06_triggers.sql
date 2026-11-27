-- =====================================================================
-- Flight Reservation System | 06_triggers.sql
-- Overbooking protection (4.8). Two triggers:
--   * BEFORE INSERT : a new CONFIRMED booking is refused if flight is full
--   * BEFORE UPDATE : changing a booking TO 'CONFIRMED' is checked too
-- =====================================================================
USE flight_reservation;

DROP TRIGGER IF EXISTS prevent_overbooking;
DROP TRIGGER IF EXISTS prevent_overbooking_update;

DELIMITER //

CREATE TRIGGER prevent_overbooking
BEFORE INSERT ON bookings
FOR EACH ROW
BEGIN
    DECLARE total_bookings INT;
    DECLARE max_seats INT;

    SELECT COUNT(*) INTO total_bookings
    FROM bookings
    WHERE schedule_id = NEW.schedule_id AND booking_status = 'CONFIRMED';

    SELECT f.seat_capacity INTO max_seats
    FROM flight_schedules fs
    JOIN flights f ON fs.flight_id = f.flight_id
    WHERE fs.schedule_id = NEW.schedule_id;

    IF NEW.booking_status = 'CONFIRMED' AND total_bookings >= max_seats THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Flight is fully booked!';
    END IF;
END//

CREATE TRIGGER prevent_overbooking_update
BEFORE UPDATE ON bookings
FOR EACH ROW
BEGIN
    DECLARE total_bookings INT;
    DECLARE max_seats INT;

    IF NEW.booking_status = 'CONFIRMED' AND OLD.booking_status <> 'CONFIRMED' THEN
        SELECT COUNT(*) INTO total_bookings
        FROM bookings
        WHERE schedule_id = NEW.schedule_id AND booking_status = 'CONFIRMED';

        SELECT f.seat_capacity INTO max_seats
        FROM flight_schedules fs
        JOIN flights f ON fs.flight_id = f.flight_id
        WHERE fs.schedule_id = NEW.schedule_id;

        IF total_bookings >= max_seats THEN
            SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Flight is fully booked!';
        END IF;
    END IF;
END//

DELIMITER ;

SHOW TRIGGERS;
