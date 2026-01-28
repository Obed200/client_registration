#!/bin/bash
# BuySellRent Digital Reception Display System - Startup Script

echo ""
echo "===================================================="
echo "  BuySellRent Reception Display System"
echo "  Starting Development Server"
echo "===================================================="
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8+ and try again"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing/updating dependencies..."
pip install -r requirements.txt -q

# Run migrations
echo "Running database migrations..."
python manage.py migrate --noinput

# Start the server
echo ""
echo "===================================================="
echo "   Server Starting..."
echo "===================================================="
echo ""
echo "   Receptionist Form: http://localhost:8000/form/"
echo "   TV Display:        http://localhost:8000/display/"
echo "   Admin Panel:       http://localhost:8000/admin/"
echo "   Clients List:      http://localhost:8000/list/"
echo ""
echo "   Admin Username: admin"
echo "   Admin Password: admin123"
echo ""
echo "   Press CTRL+C to stop the server"
echo "===================================================="
echo ""

python manage.py runserver
