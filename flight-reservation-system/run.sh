#!/usr/bin/env bash
# Linux/macOS: ./run.sh [mysql-user]   (will ask for the password)
cd "$(dirname "$0")/sql" || exit 1
mysql -u "${1:-root}" -p -t < 00_run_all.sql
