@echo off
REM BuySellRent Digital Reception Display System - Startup Script

echo.
echo ====================================================
echo   BuySellRent Reception Display System
echo   Starting Development Server
echo ====================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ and add it to PATH
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing/updating dependencies...
pip install -r requirements.txt --quiet

REM Run migrations
echo Running database migrations...
python manage.py migrate --noinput

REM Start the server
echo.
echo ====================================================
echo   Server Starting...
echo ====================================================
echo.
echo   Receptionist Form: http://localhost:8000/form/
echo   TV Display:        http://localhost:8000/display/
echo   Admin Panel:       http://localhost:8000/admin/
echo   Clients List:      http://localhost:8000/list/
echo.
echo   Admin Username: admin
echo   Admin Password: admin123
echo.
echo   Press CTRL+C to stop the server
echo ====================================================
echo.

python manage.py runserver

pause
