-- Run everything in order from the mysql client:  mysql -u root -p < sql/00_run_all.sql
-- (or from inside the client:  source sql/00_run_all.sql)
source 01_schema.sql
source 02_sample_data.sql
source 03_queries.sql
source 04_views_indexes.sql
source 05_window_case.sql
source 06_triggers.sql
source 07_tests.sql
