@echo off
title KR Peetal INDIA - Dev Server
cd /d "%~dp0"
echo ========================================================
echo        KR PEETAL INDIA - SACRED BRASS STORE
echo ========================================================
echo Starting Django Server at http://127.0.0.1:8000/
echo Admin Portal at http://127.0.0.1:8000/admin/
echo Admin Username: admin
echo Admin Password: admin123
echo ========================================================
python manage.py runserver 0.0.0.0:8000
pause
