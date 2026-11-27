@echo off
REM Windows: run.bat   (needs mysql.exe on PATH, e.g. C:\Program Files\MySQL\MySQL Server 8.0\bin)
cd /d "%~dp0sql"
mysql -u root -p -t < 00_run_all.sql
pause
