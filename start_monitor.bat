@echo off
echo ============================================================
echo NYPD Procurement Monitor - Starting...
echo ============================================================
echo.

cd /d "%~dp0"

echo Checking for updates every 60 minutes
echo Press Ctrl+C to stop monitoring
echo.

python src\scheduler.py --interval 60

pause
