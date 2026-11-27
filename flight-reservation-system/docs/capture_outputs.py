"""Runs the project's queries on a live MySQL server and stores the printed results in outputs.json.
Used only to build the PDF report. Usage: python capture_outputs.py [mysql-user]"""
import subprocess, json, sys, pathlib
USER = sys.argv[1] if len(sys.argv) > 1 else "root"
SQL = pathlib.Path(__file__).resolve().parent.parent / "sql"
def run(sql, db=True):
    cmd = ["mysql", "-u", USER, "-t", "--force"] + (["flight_reservation"] if db else [])
    r = subprocess.run(cmd, input=sql, capture_output=True, text=True)
    return (r.stdout + r.stderr).strip()
for f in ["01_schema.sql", "02_sample_data.sql"]:
    run((SQL / f).read_text(), db=False)
Q = []
def add(key, sql): Q.append((key, sql))
add("show_tables", "SHOW TABLES;")
for t in ["passengers","routes","flights","flight_schedules","bookings"]:
    add("desc_"+t, f"DESCRIBE {t};")
    add("rows_"+t, f"SELECT * FROM {t};")
add("q_gold", "SELECT * FROM passengers WHERE loyalty_tier = 'GOLD';")
add("q_order", "SELECT * FROM routes ORDER BY distance DESC;")
add("q_cols", "SELECT flight_number, seat_capacity FROM flights WHERE seat_capacity >= 180;")
add("q_count", "SELECT COUNT(*) AS total_passengers FROM passengers;")
add("q_group", "SELECT loyalty_tier, COUNT(*) AS passengers FROM passengers GROUP BY loyalty_tier ORDER BY passengers DESC;")
add("j_pb", "SELECT p.passenger_name, b.booking_id, b.seat_number, b.booking_status FROM passengers p INNER JOIN bookings b ON p.passenger_id = b.passenger_id ORDER BY b.booking_id;")
add("j_fr", "SELECT f.flight_number, r.source, r.destination, f.seat_capacity FROM flights f INNER JOIN routes r ON f.route_id = r.route_id;")
add("j_full", """SELECT p.passenger_name, f.flight_number, r.source, r.destination, fs.departure_date, fs.departure_time, b.seat_number, b.booking_status
FROM bookings b INNER JOIN passengers p ON b.passenger_id = p.passenger_id INNER JOIN flight_schedules fs ON b.schedule_id = fs.schedule_id
INNER JOIN flights f ON fs.flight_id = f.flight_id INNER JOIN routes r ON f.route_id = r.route_id ORDER BY fs.departure_date, b.booking_id;""")
add("seat_av", """SELECT fs.schedule_id, f.flight_number, r.source, r.destination, f.seat_capacity, COUNT(b.booking_id) AS booked_seats, f.seat_capacity - COUNT(b.booking_id) AS available_seats
FROM flight_schedules fs JOIN flights f ON fs.flight_id = f.flight_id JOIN routes r ON f.route_id = r.route_id
LEFT JOIN bookings b ON fs.schedule_id = b.schedule_id AND b.booking_status = 'CONFIRMED'
GROUP BY fs.schedule_id, f.flight_number, r.source, r.destination, f.seat_capacity ORDER BY fs.schedule_id;""")
add("occ", """SELECT fs.schedule_id, f.flight_number, COUNT(b.booking_id) AS booked_seats, f.seat_capacity, ROUND(COUNT(b.booking_id) * 100.0 / f.seat_capacity, 2) AS occupancy_percentage
FROM flight_schedules fs JOIN flights f ON fs.flight_id = f.flight_id
LEFT JOIN bookings b ON fs.schedule_id = b.schedule_id AND b.booking_status = 'CONFIRMED'
GROUP BY fs.schedule_id, f.flight_number, f.seat_capacity ORDER BY occupancy_percentage DESC;""")
add("cancel", "UPDATE bookings SET booking_status = 'CANCELLED' WHERE booking_id = 502;\nSELECT booking_id, passenger_id, seat_number, booking_status FROM bookings WHERE booking_id = 502;")
add("idx_before", "EXPLAIN SELECT * FROM bookings WHERE schedule_id = 401 AND booking_status = 'CONFIRMED';")
add("idx_create", "CREATE INDEX idx_schedule_status ON bookings (schedule_id, booking_status);\nSHOW INDEX FROM bookings WHERE Key_name = 'idx_schedule_status';")
add("idx_after", "EXPLAIN SELECT * FROM bookings WHERE schedule_id = 401 AND booking_status = 'CONFIRMED';")
view_sql = (SQL / "04_views_indexes.sql").read_text().split("-- 4.6 VIEW")[1]
add("view_create", "CREATE OR REPLACE VIEW" + view_sql.split("CREATE OR REPLACE VIEW")[1].split(";")[0] + ";")
run("CREATE OR REPLACE VIEW" + view_sql.split("CREATE OR REPLACE VIEW")[1].split(";")[0] + ";")
add("view_sel", "SELECT * FROM seat_availability ORDER BY schedule_id;")
add("rownum", "SELECT booking_id, passenger_id, seat_number, booking_status, ROW_NUMBER() OVER (ORDER BY booking_id) AS row_num FROM bookings;")
add("rank", "SELECT passenger_id, COUNT(*) AS total_bookings, RANK() OVER (ORDER BY COUNT(*) DESC) AS passenger_rank FROM bookings GROUP BY passenger_id ORDER BY passenger_rank, passenger_id;")
add("lag", "SELECT booking_id, booking_date, LAG(booking_date) OVER (ORDER BY booking_date, booking_id) AS previous_booking_date FROM bookings;")
add("case", "SELECT passenger_id, passenger_name, loyalty_tier, CASE loyalty_tier WHEN 'PLATINUM' THEN 1 WHEN 'GOLD' THEN 2 WHEN 'SILVER' THEN 3 ELSE 4 END AS priority_rank FROM passengers ORDER BY priority_rank, passenger_id;")
out = {}
for key, sql in Q:
    if key == "view_create": out[key] = "Query OK"; continue
    out[key] = run(sql)
# triggers
trg = (SQL / "06_triggers.sql").read_text()
subprocess.run(["mysql","-u",USER,"flight_reservation"], input=trg.replace("SHOW TRIGGERS;",""), capture_output=True, text=True)
out["trg_ok"] = run("INSERT INTO bookings VALUES (515,104,406,'F4','2026-11-14','CONFIRMED');\nSELECT schedule_id, seat_capacity, booked_seats, available_seats FROM seat_availability WHERE schedule_id = 406;")
out["trg_fail"] = run("INSERT INTO bookings VALUES (517,106,406,'F5','2026-11-14','CONFIRMED');")
out["trg_pending"] = run("INSERT INTO bookings VALUES (516,105,406,'F5','2026-11-14','PENDING');\nSELECT booking_id, schedule_id, seat_number, booking_status FROM bookings WHERE booking_id = 516;")
out["trg_upd_fail"] = run("UPDATE bookings SET booking_status = 'CONFIRMED' WHERE booking_id = 516;")
run("DELETE FROM bookings WHERE booking_id IN (515,516);")
out["counts"] = run("SELECT (SELECT COUNT(*) FROM passengers) AS total_passengers, (SELECT COUNT(*) FROM routes) AS total_routes, (SELECT COUNT(*) FROM flights) AS total_flights, (SELECT COUNT(*) FROM flight_schedules) AS total_schedules, (SELECT COUNT(*) FROM bookings) AS total_bookings;")
out["full_tables"] = run("SHOW FULL TABLES;")
out["sql"] = {k: s for k, s in Q}
pathlib.Path(__file__).with_name("outputs.json").write_text(json.dumps(out, indent=1))
print("saved", len(out), "entries")
