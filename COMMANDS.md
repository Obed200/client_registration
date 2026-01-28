# Quick Command Reference

## Starting the Server

### Windows
```batch
run_server.bat
```

### Linux/Mac
```bash
./run_server.sh
```

### Manual (All Systems)
```bash
python manage.py runserver
```

### Network Access (Two Computers)
```bash
python manage.py runserver 0.0.0.0:8000
```

---

## URLs to Access

| Feature | URL |
|---------|-----|
| Home (Redirects) | http://localhost:8000/ |
| Receptionist Form | http://localhost:8000/form/ |
| TV Display | http://localhost:8000/display/ |
| Clients History | http://localhost:8000/list/ |
| API - Latest Client | http://localhost:8000/api/latest-client/ |
| API - Clients List | http://localhost:8000/api/clients/ |
| Admin Panel | http://localhost:8000/admin/ |

---

## Useful Commands

### Database Operations
```bash
# Create migrations after model changes
python manage.py makemigrations

# Apply migrations to database
python manage.py migrate

# Check Django configuration
python manage.py check

# Show database tables
python manage.py shell
  >>> from django.db import connection
  >>> print(connection.introspection.table_names())
```

### Admin Management
```bash
# Create admin user
python manage.py createsuperuser

# Change admin password
python manage.py changepassword admin

# Login to Django shell
python manage.py shell
```

### Data Management
```bash
# Load sample data
python load_sample_data.py

# Backup database
cp db.sqlite3 db.sqlite3.backup

# Restore database
cp db.sqlite3.backup db.sqlite3

# Export data
python manage.py dumpdata clients.Client > clients_data.json

# Import data
python manage.py loaddata clients_data.json
```

### Testing & Development
```bash
# Run tests
python manage.py test clients

# Collect static files
python manage.py collectstatic

# Check for issues
python manage.py check

# Create test database copy
cp db.sqlite3 db.sqlite3.test
```

### Clean Up
```bash
# Remove .pyc files
find . -type f -name "*.pyc" -delete

# Remove __pycache__ directories
find . -type d -name "__pycache__" -exec rm -r {} +

# Reset database (WARNING: Deletes all data!)
rm db.sqlite3
python manage.py migrate
python manage.py createsuperuser
```

---

## Django Shell (Interactive Python)

Access Django environment:
```bash
python manage.py shell
```

Common commands in shell:
```python
# Import models
from clients.models import Client

# View all clients
clients = Client.objects.all()
for client in clients:
    print(client.names)

# Create a client
Client.objects.create(
    names="John Doe",
    phone="555-1234",
    product="Property",
    address="New York",
    company="buysellorrent"
)

# Update a client
client = Client.objects.first()
client.product = "New Product"
client.save()

# Delete a client
client = Client.objects.last()
client.delete()

# Filter clients
recent = Client.objects.filter(company="buysellorrent").order_by('-created_at')

# Count clients
total = Client.objects.count()

# Get latest client
latest = Client.objects.first()

# Exit shell
exit()
```

---

## Configuration Changes

### Change Database to MySQL
Edit `reception_system/settings.py`:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'reception_db',
        'USER': 'root',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

Then run:
```bash
pip install mysqlclient
python manage.py migrate
```

### Change Display Refresh Rate
Edit `clients/templates/clients/display_dashboard.html`:
```javascript
const refreshInterval = 3000; // milliseconds
// Examples: 1000 = 1 second, 5000 = 5 seconds, 10000 = 10 seconds
```

### Change Welcome Message
Edit `clients/models.py`:
```python
message = models.CharField(
    default="Your custom message here"
)
```

### Change Colors
Edit `clients/templates/clients/display_dashboard.html` CSS:
```css
--primary-color: #YOUR_COLOR;
--success-color: #YOUR_COLOR;
--accent-color: #YOUR_COLOR;
```

---

## Port Management

### Check if port is in use
```bash
# Windows
netstat -ano | findstr :8000

# Linux/Mac
lsof -i :8000
```

### Use different port
```bash
python manage.py runserver 8001
# Access: http://localhost:8001
```

---

## File/Folder Structure

View project structure:
```bash
# Windows
tree /F

# Linux/Mac
tree -L 3
```

Important folders:
- `clients/` - Main application code
- `clients/templates/` - HTML files
- `reception_system/` - Project configuration
- `media/` - Uploaded files (auto-created)
- `staticfiles/` - CSS/JS/Images (auto-created)

---

## Environment Setup

### Create Virtual Environment (Optional)
```bash
# Create
python -m venv venv

# Activate - Windows
venv\Scripts\activate

# Activate - Linux/Mac
source venv/bin/activate

# Deactivate
deactivate
```

### Install Requirements
```bash
pip install -r requirements.txt

# Upgrade pip
pip install --upgrade pip
```

---

## Troubleshooting Commands

### Check System
```bash
python manage.py check
```

### View Logs
```bash
# Check for errors in terminal output while server runs
# Or set up logging in settings.py
```

### Reset Everything
```bash
# Delete database
del db.sqlite3

# Recreate database
python manage.py migrate

# Create admin user again
python manage.py createsuperuser

# Load sample data
python load_sample_data.py
```

### Clear Cache
```bash
# Remove Django cache
python manage.py shell
  >>> from django.core.cache import cache
  >>> cache.clear()

# Clear browser cache: Press Ctrl+Shift+Delete
```

---

## Production Deployment Commands

### Collect Static Files
```bash
python manage.py collectstatic --noinput
```

### Create Superuser for Production
```bash
python manage.py createsuperuser
```

### Generate Secret Key
```bash
python manage.py shell
  >>> from django.core.management.utils import get_random_secret_key
  >>> print(get_random_secret_key())
```

### Run with Gunicorn (Production)
```bash
pip install gunicorn
gunicorn reception_system.wsgi:application --bind 0.0.0.0:8000
```

---

## Quick Fixes

### Module Not Found
```bash
pip install -r requirements.txt
```

### Port Already in Use
```bash
# Find process using port
lsof -i :8000

# Kill process
kill -9 <PID>

# Or use different port
python manage.py runserver 8001
```

### Database Locked
```bash
# Close all connections
# Delete database and recreate
rm db.sqlite3
python manage.py migrate
```

### Static Files Not Loading
```bash
python manage.py collectstatic --noinput
```

### Template Not Found
1. Check file path is correct
2. Ensure templates folder exists
3. Check TEMPLATES setting in settings.py

---

## Useful Links

- Django Documentation: https://docs.djangoproject.com/
- Bootstrap Documentation: https://getbootstrap.com/docs/
- SQLite Documentation: https://www.sqlite.org/docs.html
- Python Documentation: https://docs.python.org/3/

---

## Admin Login

**URL:** http://localhost:8000/admin/

**Default Credentials:**
```
Username: admin
Password: admin123
```

**Change Password:**
```bash
python manage.py changepassword admin
```

---

## Support & Debug

### Enable Debug Output
Add to views.py or shell:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)
logger.debug("Your debug message")
```

### Check Server Logs
- Watch terminal output while server runs
- Look for error messages with line numbers
- Check browser console (F12) for frontend errors

### Test API Endpoints
```bash
# Using curl
curl http://localhost:8000/api/latest-client/

# Or visit in browser
http://localhost:8000/api/latest-client/
http://localhost:8000/api/clients/?limit=5
```

---

## System Status Check

```bash
# All checks
python manage.py check

# Check database
python manage.py shell
  >>> from django.db import connection
  >>> connection.ensure_connection()
  >>> print("Database OK")
```

---

**Version:** 1.0  
**Last Updated:** January 28, 2026

Ready to go! Pick a command and start using your system!
