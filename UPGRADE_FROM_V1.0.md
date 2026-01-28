# UPGRADE GUIDE: v1.0 → v2.0
## Digital Reception Display System

---

## 📋 QUICK OVERVIEW

**What's New in v2.0:**
- ✅ Real-time WebSocket updates (no page refresh)
- ✅ Smart TV Kiosk Mode
- ✅ User Role-Based Access Control (Admin, Receptionist, Viewer)
- ✅ Database flexibility (SQLite/MySQL/PostgreSQL)
- ✅ Comprehensive security hardening
- ✅ Audit logging & monitoring
- ✅ Branding customization panel
- ✅ Auto-backup & data maintenance
- ✅ Production-ready deployment guide
- ✅ Mobile-optimized UI

**Breaking Changes:**
- Settings module changed
- ASGI server now required (Daphne instead of runserver)
- Environment variables mandatory
- Redis required for WebSockets
- All users need role assignments

---

## 🔄 STEP-BY-STEP UPGRADE

### STEP 1: Backup Current System

```bash
# Create complete backup before upgrading
cp -r /path/to/app /path/to/app.backup
cp db.sqlite3 db.sqlite3.backup

# Export data
python manage.py dumpdata --exclude auth.permission --exclude contenttypes > backup.json
```

### STEP 2: Install Dependencies

```bash
# Backup current requirements
pip freeze > requirements.v1.0.txt

# Install new requirements
pip install -r requirements.txt

# Key new packages:
# - Django Channels (WebSocket)
# - python-decouple (Environment variables)
# - mysqlclient (MySQL support)
# - redis (Caching)
```

### STEP 3: Configuration Migration

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your settings
nano .env

# Key settings to update:
# - DEBUG=False (for production)
# - SECRET_KEY (generate new one)
# - ALLOWED_HOSTS
# - DATABASE settings (keep SQLite for now)
# - REDIS_HOST/PORT
```

### STEP 4: Django Settings Update

**OLD:** `reception_system/settings.py`  
**NEW:** `reception_system/settings_production.py`

```bash
# Update Django settings module
export DJANGO_SETTINGS_MODULE=reception_system.settings_production

# Or update your startup script
```

### STEP 5: Database Migrations

```bash
# Create new migrations for new models
python manage.py makemigrations

# Run migrations
python manage.py migrate

# Output should show:
# - UserProfile table
# - BrandingSettings table
# - AuditLog table
# - BackupLog table
# - Client schema updates
```

### STEP 6: Create User Profiles

```bash
# Auto-create profiles for existing users
python manage.py shell
>>> from clients.models import UserProfile
>>> from django.contrib.auth.models import User
>>> for user in User.objects.all():
...     UserProfile.objects.get_or_create(
...         user=user, 
...         defaults={'role': 'admin' if user.is_superuser else 'receptionist'}
...     )
>>> exit()
```

### STEP 7: Initialize Branding

```bash
python manage.py shell
>>> from clients.models import BrandingSettings
>>> BrandingSettings.objects.get_or_create(
...     pk=1,
...     defaults={
...         'company_name': 'BuySellRent',
...         'primary_color': '#2c3e50',
...         'secondary_color': '#e74c3c',
...     }
... )
>>> exit()
```

### STEP 8: Collect Static Files

```bash
python manage.py collectstatic --noinput
```

### STEP 9: Install & Start Redis

```bash
# Ubuntu/Debian
sudo apt-get install redis-server
sudo systemctl start redis-server
sudo systemctl enable redis-server

# Verify
redis-cli ping
# Response: PONG
```

### STEP 10: Test Application

```bash
# Run health check
curl http://localhost:8000/health/

# Access login page
curl http://localhost:8000/login/

# Check WebSocket connection
# (from browser console)
# const ws = new WebSocket('ws://localhost:8000/ws/client-updates/');
# ws.onopen = () => console.log('Connected');
```

### STEP 11: Update Startup Scripts

**OLD: `run_server.bat`**
```batch
cd /D "%~dp0"
python manage.py runserver
```

**NEW: `run_server.bat`**
```batch
@echo off
cd /D "%~dp0"

REM Start Redis first
echo Starting Redis...
redis-server --port 6379

REM In another terminal, start Django
echo Starting Django with Daphne...
daphne -b 0.0.0.0 -p 8000 reception_system.asgi:application

REM Or use Gunicorn for production
REM gunicorn --bind 0.0.0.0:8000 reception_system.wsgi:application
```

**LINUX/MAC: `run_server.sh`**
```bash
#!/bin/bash

# Start Redis in background
redis-server --port 6379 &
REDIS_PID=$!

# Start Django with Daphne
echo "Starting Django Channels server..."
daphne -b 0.0.0.0 -p 8000 reception_system.asgi:application

# Cleanup
kill $REDIS_PID
```

### STEP 12: Verify Functionality

```bash
# Test receptionist form
# 1. Go to http://localhost:8000/form/
# 2. Fill and submit a client
# 3. Check database: SELECT * FROM clients_client;

# Test real-time display
# 1. Open http://localhost:8000/display/ in new tab
# 2. Submit client from form
# 3. Display should update instantly (no refresh)

# Test admin panel
# 1. Go to http://localhost:8000/admin/
# 2. Login with superuser
# 3. Should see new models: UserProfile, BrandingSettings, AuditLog

# Test audit logging
# 1. Check database: SELECT * FROM clients_auditlog;
# 2. Should see login, client creation events

# Test role-based access
# 1. Create receptionist user
# 2. Can only access form and display
# 3. Cannot access admin
```

---

## 🔄 MIGRATION SCENARIOS

### Scenario A: SQLite → Keep SQLite
**Timeline**: 5 minutes  
**Risk**: Low

```bash
# Just upgrade, no database changes
# Keep existing db.sqlite3
# Works immediately
```

### Scenario B: SQLite → MySQL
**Timeline**: 30 minutes  
**Risk**: Medium

```bash
# 1. Create MySQL database
mysql -u root -p < create_db.sql

# 2. Dump SQLite data
python manage.py dumpdata --exclude auth.permission --exclude contenttypes > data.json

# 3. Update .env to use MySQL
# DB_ENGINE=mysql
# DB_HOST=localhost
# DB_USER=reception_user
# DB_PASSWORD=...
# DB_NAME=reception_db

# 4. Run migrations
python manage.py migrate

# 5. Load data
python manage.py loaddata data.json
```

### Scenario C: Distributed System (Multi-Computer)
**Timeline**: 45 minutes  
**Risk**: Medium

```bash
# Receptionist Computer:
# 1. Install application
# 2. Configure .env with central database
# 3. Start form server

# TV Display Computer:
# 1. Install minimal application (no form)
# 2. Same .env for database connection
# 3. Start display server

# Both connect to same database
# Real-time updates via Redis + WebSocket
```

---

## 🚨 TROUBLESHOOTING

### Issue 1: "ModuleNotFoundError: No module named 'channels'"
**Solution**: Run `pip install -r requirements.txt` again

### Issue 2: "Redis connection refused"
**Solution**: 
```bash
# Start Redis
redis-server
# Or Windows
redis-server.exe
```

### Issue 3: "Database migration error"
**Solution**:
```bash
# Rollback to last migration
python manage.py migrate clients 0001

# Create new migrations
python manage.py makemigrations

# Run again
python manage.py migrate
```

### Issue 4: "WebSocket connection failed"
**Solution**:
```bash
# Check Redis is running
redis-cli ping
# Should return: PONG

# Check Daphne output for errors
# Ensure ASGI_APPLICATION in settings points to asgi.py

# Check firewall allows port 8000
netstat -an | grep 8000
```

### Issue 5: "Static files 404 errors"
**Solution**:
```bash
# Collect static files
python manage.py collectstatic --noinput

# Check directory exists
ls -la staticfiles/
```

---

## ✅ POST-UPGRADE CHECKLIST

- [ ] All dependencies installed
- [ ] `.env` file configured
- [ ] Settings module updated
- [ ] Migrations applied successfully
- [ ] User profiles created
- [ ] Branding settings initialized
- [ ] Static files collected
- [ ] Redis running
- [ ] Login page loads
- [ ] Form submission works
- [ ] Real-time display updates
- [ ] Admin panel accessible
- [ ] Audit logs created
- [ ] Backup working
- [ ] Health check endpoint responding
- [ ] All old functionality works

---

## 📊 COMPARISON TABLE

| Feature | v1.0 | v2.0 |
|---------|------|------|
| Display Refresh | 3-second polling | Real-time WebSocket |
| User Roles | None | Admin, Receptionist, Viewer |
| Databases | SQLite only | SQLite, MySQL, PostgreSQL |
| Kiosk Mode | No | Yes (auto fullscreen) |
| Branding | Hard-coded | Customizable panel |
| Audit Logging | No | Full audit trail |
| Security | Basic | Production-hardened |
| Mobile Responsive | Yes | Enhanced |
| Deployment | Simple | Enterprise-ready |
| Documentation | 50 pages | 100+ pages |
| Startup Time | < 5s | < 10s |

---

## 🎓 TRAINING UPDATES

### For Receptionists
- ✅ Form works exactly the same
- ✅ Data appears on TV instantly (faster!)
- ✅ Login now required (security)
- ✅ Password must be 8+ characters (security)

### For Admins
- ✅ New admin features (branding, users, logs)
- ✅ More control over system (roles, audit)
- ✅ Better monitoring (health check, status dashboard)
- ✅ Easier backups & recovery

### For DevOps
- ✅ Production-ready deployment guide
- ✅ Security hardening checklist
- ✅ Automated backups support
- ✅ Database migration support
- ✅ Monitoring & alerting ready

---

## 📚 NEW DOCUMENTATION

Created during upgrade:
1. **UPGRADE_IMPLEMENTATION_GUIDE.md** - Technical implementation details
2. **DEPLOYMENT_PRODUCTION.md** - Enterprise deployment
3. **SECURITY_HARDENING.md** - Security best practices
4. **KIOSK_SETUP_GUIDE.md** - Smart TV kiosk configuration (upcoming)
5. **BACKUP_RECOVERY_GUIDE.md** - Data protection (upcoming)
6. **WEBSOCKET_TROUBLESHOOTING.md** - WebSocket debugging (upcoming)

---

## 🔄 ROLLBACK PLAN

If upgrade fails, rollback to v1.0:

```bash
# Stop application
ctrl+c

# Restore backup
rm -rf /path/to/app
cp -r /path/to/app.backup /path/to/app

# Restore database
cp db.sqlite3.backup db.sqlite3

# Start old version
python manage.py runserver

# Application running on v1.0
```

---

## 📞 SUPPORT

### Common Questions

**Q: Do I have to upgrade?**  
A: No, v1.0 still works. v2.0 is recommended for production.

**Q: Can I keep using SQLite?**  
A: Yes, SQLite support continues. MySQL recommended for production.

**Q: What about existing data?**  
A: All data migrates automatically. No data loss.

**Q: Will forms look different?**  
A: No, UI is backward compatible. Same look and feel.

**Q: Do I need new hardware?**  
A: No, minimum requirements unchanged. Redis needed (small memory overhead).

### Getting Help

1. Check **UPGRADE_IMPLEMENTATION_GUIDE.md**
2. Review error messages in **logs/reception.log**
3. Check **TROUBLESHOOTING** section
4. Review **DEPLOYMENT_PRODUCTION.md**

---

## ✨ BENEFITS SUMMARY

### For Business
- ✅ Instant display updates (better customer experience)
- ✅ Enterprise security (peace of mind)
- ✅ Audit trail (compliance)
- ✅ Better branding (professional appearance)
- ✅ Scalability (grow your business)

### For Operations
- ✅ Role-based access (better control)
- ✅ Comprehensive logging (troubleshooting)
- ✅ Automated backups (disaster recovery)
- ✅ Health monitoring (proactive)
- ✅ Easy upgrades (future-proof)

### For Technology
- ✅ Modern stack (WebSockets, ASGI)
- ✅ Production-hardened (security)
- ✅ Database flexibility (cost optimization)
- ✅ Clean architecture (maintainability)
- ✅ Comprehensive docs (knowledge)

---

## 🎉 COMPLETION CHECKLIST

- [ ] Backup created and tested
- [ ] All dependencies installed
- [ ] Configuration files created
- [ ] Database migrations complete
- [ ] User profiles assigned
- [ ] All tests passing
- [ ] Documentation reviewed
- [ ] Team trained
- [ ] System monitoring configured
- [ ] Disaster recovery plan ready

---

**Upgrade Status: READY FOR DEPLOYMENT**

See **DEPLOYMENT_PRODUCTION.md** for next steps.

