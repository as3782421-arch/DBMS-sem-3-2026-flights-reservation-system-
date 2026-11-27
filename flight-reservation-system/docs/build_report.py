"""Builds Flight_Reservation_System_Report.pdf.   Edit the 6 lines below, then run:
    pip install reportlab
    python build_report.py
Uses outputs.json (real query results captured from a live database)."""
import json, pathlib
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, PageBreak,
                                Preformatted, Image, KeepTogether, Table, TableStyle)

# ---------------- EDIT THESE ----------------
STUDENT_NAME = "YOUR NAME"
ROLL_NO      = "YOUR ROLL NO"
COURSE       = "B.Tech CSE (Data Science)"
SEMESTER     = "3"
TEACHER      = "TEACHER NAME"
SUBMISSION   = "DD Month YYYY"
# --------------------------------------------

HERE = pathlib.Path(__file__).resolve().parent
O = json.loads((HERE / "outputs.json").read_text())
for _k in ("trg_fail", "trg_upd_fail"):   # keep only the ERROR line (the statement is already shown above it)
    O[_k] = [l for l in O[_k].splitlines() if l.startswith("ERROR")][-1]
NAVY = colors.HexColor("#12315c")
ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Heading1"], textColor=NAVY, fontSize=18, spaceBefore=6, spaceAfter=10)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], textColor=NAVY, fontSize=13, spaceBefore=10, spaceAfter=5)
B  = ParagraphStyle("B", parent=ss["BodyText"], fontSize=10.5, leading=15, spaceAfter=6)
CAP = ParagraphStyle("CAP", parent=B, fontSize=9, alignment=1, textColor=colors.HexColor("#444444"), spaceAfter=12, fontName="Helvetica-Oblique")
BUL = ParagraphStyle("BUL", parent=B, leftIndent=16, bulletIndent=4, spaceAfter=3)

def clean(t):
    """Drop blank lines and the dashed separator lines the mysql client prints around errors."""
    return "\n".join(l for l in t.splitlines() if l.strip() and set(l.strip()) != {"-"})
import textwrap
def wrap_sql(t):
    out = []
    for l in t.splitlines():
        out += textwrap.wrap(l, 100, subsequent_indent="    ", break_long_words=False) or [""]
    return "\n".join(out)
def mono(text, bg="#f3f5f8", is_sql=False):
    text = clean(wrap_sql(text) if is_sql else text) or "Query OK"; lines = text.splitlines() or [""]
    width = max(len(l) for l in lines)
    size = max(5.2, min(8.2, 485 / (0.6 * max(width, 1))))
    st = ParagraphStyle("m", fontName="Courier", fontSize=size, leading=size * 1.22, backColor=colors.HexColor(bg),
                        borderPadding=5, spaceAfter=2, leftIndent=2)
    return Preformatted(text, st)
def block(sql_key, out_key, caption, n, sql=None):
    sql = sql if sql is not None else O["sql"].get(sql_key, "")
    items = []
    if sql: items.append(mono(sql.strip(), "#e8eef9", is_sql=True))
    items += [Spacer(1, 3), mono(O[out_key]), Paragraph(f"FIGURE {n}: {caption}", CAP)]
    return items
def bullets(lst): return [Paragraph(t, BUL, bulletText="•") for t in lst]
def numbered(lst): return [Paragraph(t, BUL, bulletText=f"{i}.") for i, t in enumerate(lst, 1)]

def cover(c, d):
    w, h = A4
    c.setFillColor(NAVY); c.rect(0, h - 9 * cm, w, 9 * cm, fill=1, stroke=0)
    c.setFillColor(colors.white); c.setFont("Helvetica-Bold", 34)
    c.drawCentredString(w / 2, h - 4.6 * cm, "FLIGHT RESERVATION")
    c.drawCentredString(w / 2, h - 6.2 * cm, "SYSTEM")
    c.setFont("Helvetica", 14); c.drawCentredString(w / 2, h - 7.8 * cm, "A Database Management System Project  |  MySQL 8.0")
    y = h - 13 * cm
    rows = [("Name", STUDENT_NAME), ("Roll No", ROLL_NO), ("Course", COURSE), ("Semester", SEMESTER),
            ("Subject", "Database Management System"), ("Submitted to", TEACHER), ("Submission date", SUBMISSION)]
    for k, v in rows:
        c.setFillColor(NAVY); c.setFont("Helvetica-Bold", 13); c.drawString(4 * cm, y, k.upper() + ":")
        c.setFillColor(colors.black); c.setFont("Helvetica", 13); c.drawString(9.6 * cm, y, v); y -= 1.1 * cm
def footer(c, d):
    c.setFont("Helvetica", 9); c.setFillColor(colors.grey)
    c.drawCentredString(A4[0] / 2, 1.2 * cm, f"{d.page}")
    c.drawString(2 * cm, 1.2 * cm, "Flight Reservation System"); c.drawRightString(A4[0] - 2 * cm, 1.2 * cm, STUDENT_NAME)

doc = BaseDocTemplate(str(HERE / "Flight_Reservation_System_Report.pdf"), pagesize=A4, title="Flight Reservation System",
                      author=STUDENT_NAME, leftMargin=2*cm, rightMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)
fr = Frame(2*cm, 2*cm, A4[0]-4*cm, A4[1]-4*cm, id="f")
doc.addPageTemplates([PageTemplate(id="cover", frames=[fr], onPage=cover, autoNextPageTemplate="body"),
                      PageTemplate(id="body", frames=[fr], onPage=footer)])

S = [Spacer(1, 1), PageBreak()]
# ---- Introduction
S += [Paragraph("INTRODUCTION", H1),
 Paragraph("The Flight Reservation System is a database management project that stores and organises flight reservation data: passengers, routes, flights, flight schedules and bookings. Its purpose is to make this data easy to store, retrieve, update and protect from errors such as double-booked seats or overbooked flights.", B),
 Paragraph("The project is implemented in <b>MySQL 8.0</b> using relational tables, primary and foreign keys, constraints, SQL queries, joins, a view, an index, window functions, a CASE expression and triggers. It shows how database concepts solve a real-world reservation problem.", B),
 Paragraph("OBJECTIVES", H1)]
S += numbered([
 "<b>Passenger management</b> - store passenger ID, name, email, phone and loyalty tier.",
 "<b>Flight and route management</b> - store flight numbers, seat capacity and source/destination/distance.",
 "<b>Schedule management</b> - store departure date, departure and arrival time and schedule status.",
 "<b>Booking management</b> - store seat number, booking date and booking status for every ticket.",
 "<b>Seat availability</b> - always calculate seats booked and seats still free for each schedule.",
 "<b>Data integrity</b> - use primary keys, foreign keys, UNIQUE and CHECK constraints so invalid data is rejected.",
 "<b>Efficient retrieval</b> - use JOINs, views and an index for fast, simple access to information.",
 "<b>Prevent overbooking</b> - use triggers so a flight can never hold more confirmed bookings than it has seats."])
S += [PageBreak(), Paragraph("SOFTWARE AND HARDWARE REQUIREMENTS", H1), Paragraph("Software", H2)]
S += bullets(["Operating system: Microsoft Windows (any OS that runs MySQL works)", "DBMS: MySQL Server 8.0", "Interface: MySQL command-line client", "Language: Structured Query Language (SQL)", "Version control: Git and GitHub", "Documentation: this PDF report and the README file"])
S += [Paragraph("Hardware", H2)] + bullets(["A computer or laptop with a modern processor", "At least 4 GB RAM", "A few hundred MB of free disk space", "Keyboard and mouse"])
# ---- Design
S += [PageBreak(), Paragraph("DATABASE DESIGN", H1),
 Paragraph("A database named <b>flight_reservation</b> follows the relational (RDBMS) approach. It has five tables connected by primary and foreign keys, which keeps data consistent and avoids duplication.", B)]
tbl = [["Table", "Purpose", "Key columns"],
 ["passengers", "Who is travelling", "passenger_id (PK), name, email (unique), phone, loyalty_tier"],
 ["routes", "Source to destination paths", "route_id (PK), source, destination, distance"],
 ["flights", "Aircraft service on a route", "flight_id (PK), flight_number, route_id (FK), seat_capacity"],
 ["flight_schedules", "A flight on a date and time", "schedule_id (PK), flight_id (FK), date, times, status"],
 ["bookings", "One passenger, one seat, one schedule", "booking_id (PK), passenger_id (FK), schedule_id (FK), seat_number, status"]]
tbl = [[Paragraph(str(c), ParagraphStyle("t", parent=B, fontSize=9, leading=12, textColor=colors.white if r == 0 else colors.black, fontName="Helvetica-Bold" if r == 0 else "Helvetica")) for c in row] for r, row in enumerate(tbl)]
t = Table(tbl, colWidths=[3.2*cm, 5*cm, 8.8*cm]); t.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), NAVY), ("GRID", (0,0), (-1,-1), .5, colors.grey), ("VALIGN", (0,0), (-1,-1), "TOP"), ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#f3f5f8")])]))
S += [t, Spacer(1, 8), Paragraph("Relationships", H2)] + bullets([
 "One route contains many flights (flights.route_id references routes).",
 "One flight has many schedules (flight_schedules.flight_id references flights).",
 "One schedule receives many bookings (bookings.schedule_id references flight_schedules).",
 "One passenger makes many bookings (bookings.passenger_id references passengers).",
 "<b>UNIQUE (schedule_id, seat_number)</b> guarantees two people never hold the same seat on the same flight.",
 "<b>CHECK</b> constraints allow only valid values for loyalty tier, booking status, schedule status, distance and capacity.",
 "Available seats are <i>calculated</i> (by a view) instead of stored, so they can never become out of date."])
S += [PageBreak(), Paragraph("ENTITY RELATIONSHIP (ER) DIAGRAM", H1), Image(str(HERE / "er_diagram.png"), width=17*cm, height=17*cm*7.6/14*1.02),
 Spacer(1, 6), Paragraph("The diagram shows the five entities and their 1:N relationships: a route contains flights, a flight has schedules, a schedule receives bookings and a passenger makes bookings.", B)]
# ---- SQL implementation
n = 1
S += [PageBreak(), Paragraph("SQL IMPLEMENTATION", H1),
 Paragraph("The scripts are numbered 01 to 07 and run in order (see the README in the GitHub repository). Everything below is the real output produced by running them. Note: query plans shown by EXPLAIN may differ slightly between MySQL versions.", B),
 Paragraph("1. Database creation", H2),
 Paragraph("The database is created with <font face='Courier'>CREATE DATABASE flight_reservation;</font> and selected with <font face='Courier'>USE flight_reservation;</font>. Re-running the schema script drops and recreates it, so the project can always be reset.", B),
 Paragraph("2. Table creation", H2),
 Paragraph("Five tables are created. Their structures, as shown by DESCRIBE, follow.", B)]
SCHEMA = (HERE.parent / "sql" / "01_schema.sql").read_text()
CREATES = {c.split("(")[0].strip().split()[0]: "CREATE TABLE " + c.split(";")[0] + ";" for c in SCHEMA.split("CREATE TABLE ")[1:]}
for tname in ["passengers","routes","flights","flight_schedules","bookings"]:
    S += block("desc_"+tname, "desc_"+tname, f"{tname.upper()} TABLE: CREATE STATEMENT AND STRUCTURE", n, sql=CREATES[tname] + "\nDESCRIBE " + tname + ";"); n += 1
S += [Paragraph("3. Data insertion", H2), Paragraph("Sample rows were inserted with INSERT INTO: 10 passengers, 8 routes, 8 flights, 10 schedules and 14 bookings. Flight 6E606 deliberately has only 4 seats so the overbooking trigger can be demonstrated.", B)]
for tname in ["passengers","routes","flights","flight_schedules","bookings"]:
    S += block("rows_"+tname, "rows_"+tname, f"{tname.upper()} RECORDS", n); n += 1
S += [Paragraph("4. SQL queries and operations", H2), Paragraph("4.1 Basic queries", H2),
 Paragraph("SELECT, WHERE, ORDER BY, COUNT and GROUP BY retrieve, filter, sort and summarise data.", B)]
for k, cap in [("q_gold","WHERE CLAUSE - GOLD PASSENGERS"),("q_order","ORDER BY - LONGEST ROUTES FIRST"),("q_cols","WHERE ON SELECTED COLUMNS"),("q_count","COUNT() FUNCTION"),("q_group","GROUP BY - PASSENGERS PER TIER")]:
    S += block(k, k, cap, n); n += 1
S += [Paragraph("4.2 JOIN operations", H2), Paragraph("JOINs combine tables through their key columns. The last query joins all five tables to give a complete booking record.", B)]
for k, cap in [("j_pb","PASSENGER AND BOOKING DETAILS"),("j_fr","FLIGHT AND ROUTE DETAILS"),("j_full","COMPLETE BOOKING DETAILS (5-TABLE JOIN)")]:
    S += block(k, k, cap, n); n += 1
S += [Paragraph("4.3 Seat availability and occupancy", H2), Paragraph("Only CONFIRMED bookings occupy a seat. A LEFT JOIN keeps flights that have no bookings yet (shown with 0 booked).", B)]
for k, cap in [("seat_av","SEAT AVAILABILITY"),("occ","FLIGHT SEAT OCCUPANCY PERCENTAGE")]:
    S += block(k, k, cap, n); n += 1
S += [Paragraph("4.4 Booking cancellation", H2), Paragraph("UPDATE changes a booking's status to CANCELLED. A cancelled booking no longer counts as an occupied seat.", B)]
S += block("cancel", "cancel", "UPDATING BOOKING STATUS TO CANCELLED", n); n += 1
S += [Paragraph("4.5 Indexing and query optimisation", H2), Paragraph("A composite index on bookings (schedule_id, booking_status) speeds up the most common lookup. EXPLAIN shows the execution plan before and after. With only a few rows the difference is small, but on a large table the index avoids scanning every row.", B)]
S += block("idx_before", "idx_before", "QUERY PLAN BEFORE THE INDEX", n); n += 1
S += block("idx_create", "idx_create", "CREATING THE INDEX", n); n += 1
S += block("idx_after", "idx_after", "QUERY PLAN AFTER THE INDEX", n); n += 1
S += [Paragraph("4.6 Views", H2), Paragraph("A view is a saved query that behaves like a virtual table. The view <b>seat_availability</b> shows each schedule with capacity, booked and available seats so the long query need not be retyped.", B)]
S += block("view_create", "view_create", "CREATING THE seat_availability VIEW", n); n += 1
S += block("view_sel", "view_sel", "READING THE VIEW", n); n += 1
S += [Paragraph("4.7 Window functions", H2), Paragraph("Window functions calculate across related rows without collapsing them: ROW_NUMBER numbers rows, RANK ranks passengers by number of bookings (ties share a rank) and LAG reads the previous row's value.", B)]
for k, cap in [("rownum","ROW_NUMBER()"),("rank","RANK()"),("lag","LAG()")]:
    S += block(k, k, cap, n); n += 1
S += [Paragraph("4.8 Triggers - preventing overbooking", H2),
 Paragraph("A trigger runs automatically when a table changes. Two BEFORE triggers protect the bookings table: <b>prevent_overbooking</b> (on INSERT) and <b>prevent_overbooking_update</b> (when a booking is changed to CONFIRMED). Each counts the confirmed bookings of the schedule, compares with the flight's seat capacity and raises the error <i>Flight is fully booked!</i> if there is no seat left.", B),
]
TRG = (HERE.parent / "sql" / "06_triggers.sql").read_text().split("DELIMITER //")[1].split("DELIMITER ;")[0].replace("//", ";").strip()
S += [Preformatted("", ss["Normal"]), mono("DELIMITER //\n" + TRG + "\nDELIMITER ;", "#e8eef9", is_sql=True), Paragraph("FIGURE %d: TRIGGER DEFINITIONS" % n, CAP)]; n += 1
S += [Paragraph("Demonstration on flight 6E606 (4 seats, 3 already confirmed):", B)]
S += block("", "trg_ok", "4TH CONFIRMED BOOKING ACCEPTED - FLIGHT NOW FULL", n, sql="INSERT INTO bookings VALUES (515,104,406,'F4','2026-11-14','CONFIRMED');\nSELECT schedule_id, seat_capacity, booked_seats, available_seats FROM seat_availability WHERE schedule_id = 406;"); n += 1
S += block("", "trg_fail", "5TH CONFIRMED BOOKING REJECTED BY THE TRIGGER", n, sql="INSERT INTO bookings VALUES (517,106,406,'F5','2026-11-14','CONFIRMED');"); n += 1
S += block("", "trg_pending", "A PENDING BOOKING IS STILL ALLOWED", n, sql="INSERT INTO bookings VALUES (516,105,406,'F5','2026-11-14','PENDING');\nSELECT booking_id, schedule_id, seat_number, booking_status FROM bookings WHERE booking_id = 516;"); n += 1
S += block("", "trg_upd_fail", "CONFIRMING IT LATER IS ALSO REJECTED (UPDATE TRIGGER)", n, sql="UPDATE bookings SET booking_status = 'CONFIRMED' WHERE booking_id = 516;"); n += 1
S += [Paragraph("4.9 Passenger priority (CASE)", H2), Paragraph("A CASE expression gives conditional logic: PLATINUM = 1, GOLD = 2, SILVER = 3.", B)]
S += block("case", "case", "PASSENGER PRIORITY USING CASE", n); n += 1
S += [Paragraph("4.10 Final verification", H2), Paragraph("SHOW FULL TABLES lists five base tables and one view, and record counts confirm the inserted data.", B)]
S += block("", "full_tables", "TABLES AND VIEW", n, sql="SHOW FULL TABLES;"); n += 1
S += block("", "counts", "RECORD COUNTS", n); n += 1
# ---- end
S += [PageBreak(), Paragraph("CONCLUSION", H1),
 Paragraph("The Flight Reservation System was designed and implemented in MySQL 8.0. Five related tables manage passengers, routes, flights, schedules and bookings. Primary keys, foreign keys, UNIQUE and CHECK constraints protect data integrity.", B),
 Paragraph("SQL operations (INSERT, SELECT, UPDATE, JOINs, aggregates) and advanced features (a view, an index, window functions, CASE and triggers) were demonstrated. The triggers prevent overbooking both when a booking is created and when it is later confirmed. The project shows how DBMS concepts apply to a real-world reservation problem.", B),
 Paragraph("LIMITATIONS", H1)]
S += bullets(["The system is a database only; there is no user interface.", "Sample data is small and fictional.", "Seat numbers are free text; seat maps per aircraft are not modelled.", "Triggers check capacity at the moment of insertion; heavy simultaneous bookings would need transaction locking in a real system."])
S += [Paragraph("FUTURE SCOPE", H1)] + numbered(["<b>Online booking system</b> - a web or mobile interface for passengers.", "<b>Payment integration</b> - secure online ticket payment.", "<b>Passenger login</b> - registration and individual accounts.", "<b>Notifications</b> - email/SMS for confirmations and cancellations.", "<b>Admin dashboard</b> - manage flights, routes, schedules and passengers.", "<b>Ticket generation</b> - digital tickets with booking details."])
S += [Paragraph("REFERENCES", H1)] + numbered(["MySQL 8.0 Reference Manual - https://dev.mysql.com/doc/refman/8.0/en/", "MySQL official website - https://www.mysql.com/", "W3Schools SQL Tutorial - https://www.w3schools.com/sql/", "DBMS lecture notes and classroom materials.", "Project source code (GitHub): add your repository link here."])
doc.build(S)
print("built")
