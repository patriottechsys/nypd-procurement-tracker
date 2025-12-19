@echo off
echo ======================================================================
echo NYPD Procurement Tracker - Starting Web Dashboard
echo ======================================================================
echo.
echo Dashboard will be available at: http://localhost:5000
echo Press Ctrl+C to stop the server
echo.
echo ======================================================================
echo.

cd /d "%~dp0"
python web\app.py

pause
