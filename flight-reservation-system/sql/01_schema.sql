-- =====================================================================
-- Flight Reservation System | 01_schema.sql
-- Creates the database and the five tables (with PK, FK, CHECK, UNIQUE).
-- Target: MySQL 8.0
-- =====================================================================
DROP DATABASE IF EXISTS flight_reservation;
CREATE DATABASE flight_reservation;
USE flight_reservation;

-- 1. Passengers: who is travelling
CREATE TABLE passengers (
    passenger_id   INT PRIMARY KEY,
    passenger_name VARCHAR(100) NOT NULL,
    email          VARCHAR(100) UNIQUE,
    phone          VARCHAR(15),
    loyalty_tier   VARCHAR(20) NOT NULL DEFAULT 'SILVER',
    CONSTRAINT chk_loyalty CHECK (loyalty_tier IN ('SILVER','GOLD','PLATINUM'))
);

-- 2. Routes: from where to where
CREATE TABLE routes (
    route_id    INT PRIMARY KEY,
    source      VARCHAR(50) NOT NULL,
    destination VARCHAR(50) NOT NULL,
    distance    INT NOT NULL,
    CONSTRAINT chk_distance CHECK (distance > 0),
    CONSTRAINT chk_diff_cities CHECK (source <> destination)
);

-- 3. Flights: the aircraft service flying a route
CREATE TABLE flights (
    flight_id       INT PRIMARY KEY,
    flight_number   VARCHAR(20) NOT NULL,
    route_id        INT NOT NULL,
    seat_capacity   INT NOT NULL,
    CONSTRAINT chk_capacity CHECK (seat_capacity > 0),
    FOREIGN KEY (route_id) REFERENCES routes(route_id)
);

-- 4. Flight_Schedules: a flight on a particular day and time
--    (available seats are NOT stored here; they are calculated by a view,
--     so the number can never go out of date)
CREATE TABLE flight_schedules (
    schedule_id    INT PRIMARY KEY,
    flight_id      INT NOT NULL,
    departure_date DATE NOT NULL,
    departure_time TIME NOT NULL,
    arrival_time   TIME NOT NULL,
    schedule_status VARCHAR(20) NOT NULL DEFAULT 'SCHEDULED',
    CONSTRAINT chk_sched_status CHECK (schedule_status IN ('SCHEDULED','DELAYED','CANCELLED','COMPLETED')),
    FOREIGN KEY (flight_id) REFERENCES flights(flight_id)
);

-- 5. Bookings: one passenger, one seat, one scheduled flight
CREATE TABLE bookings (
    booking_id     INT PRIMARY KEY,
    passenger_id   INT NOT NULL,
    schedule_id    INT NOT NULL,
    seat_number    VARCHAR(10) NOT NULL,
    booking_date   DATE NOT NULL,
    booking_status VARCHAR(20) NOT NULL DEFAULT 'PENDING',
    CONSTRAINT chk_book_status CHECK (booking_status IN ('PENDING','CONFIRMED','CANCELLED')),
    FOREIGN KEY (passenger_id) REFERENCES passengers(passenger_id),
    FOREIGN KEY (schedule_id)  REFERENCES flight_schedules(schedule_id),
    CONSTRAINT uq_seat UNIQUE (schedule_id, seat_number)
);
