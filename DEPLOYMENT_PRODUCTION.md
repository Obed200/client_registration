# PRODUCTION DEPLOYMENT GUIDE
## Digital Reception Display System v2.0

---

## 📋 PRE-DEPLOYMENT CHECKLIST

- [ ] Code review completed
- [ ] All tests passing
- [ ] Security audit completed
- [ ] Database backups created
- [ ] Domain/IP address configured
- [ ] SSL certificate obtained (if HTTPS)
- [ ] Redis server available
- [ ] Database server prepared (MySQL/PostgreSQL)
- [ ] Team trained on new features

---

## 🚀 DEPLOYMENT STEPS

### Phase 1: Environment Preparation

#### 1.1 Server Setup
```bash
# Update system
sudo apt-get update && sudo apt-get upgrade -y

# Install system dependencies
sudo apt-get install -y python3.9 python3-pip python3-venv
sudo apt-get install -y mysql-server redis-server
sudo apt-get install -y nginx supervisor

# Create application user
sudo useradd -m -s /bin/bash reception
sudo su - reception
```

#### 1.2 Application Setup
```bash
# Clone repository
git clone <your-repo> /home/reception/app
cd /home/reception/app

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

#### 1.3 Environment Configuration
```bash
# Create .env file
cp .env.example .env

# Edit with production values
nano .env
```

**.env Production Example:**
```env
DEBUG=False
SECRET_KEY=<generate-random-key>
ALLOWED_HOSTS=your-domain.com,www.your-domain.com,your-ip
ENVIRONMENT=production

DB_ENGINE=mysql
DB_HOST=localhost
DB_PORT=3306
DB_USER=reception_user
DB_PASSWORD=<secure-password>
DB_NAME=reception_db

REDIS_HOST=localhost
REDIS_PORT=6379

SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
SECURE_HSTS_SECONDS=31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS=True

SITE_NAME=BuySellRent
SITE_COLOR=#2c3e50
SITE_SECONDARY_COLOR=#e74c3c

ENABLE_KIOSK_MODE=True
ENABLE_AUDIT_LOG=True
ENABLE_AUTO_BACKUP=True
AUTO_BACKUP_DAYS=7
```

### Phase 2: Database Setup

#### 2.1 Create MySQL Database
```bash
# Login to MySQL
mysql -u root -p

# Create database
CREATE DATABASE reception_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

# Create user with privileges
CREATE USER 'reception_user'@'localhost' IDENTIFIED BY '<secure-password>';
GRANT ALL PRIVILEGES ON reception_db.* TO 'reception_user'@'localhost';

# For remote access:
CREATE USER 'reception_user'@'%' IDENTIFIED BY '<secure-password>';
GRANT ALL PRIVILEGES ON reception_db.* TO 'reception_user'@'%';

FLUSH PRIVILEGES;
EXIT;
```

#### 2.2 Run Migrations
```bash
cd /home/reception/app
source venv/bin/activate

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Collect static files
python manage.py collectstatic --noinput

# Create logs directory
mkdir -p logs
```

#### 2.3 Initialize Branding
```bash
python manage.py shell
>>> from clients.models import BrandingSettings
>>> BrandingSettings.objects.create(
...     company_name='BuySellRent',
...     primary_color='#2c3e50',
...     secondary_color='#e74c3c',
...     enable_kiosk_mode=True
... )
>>> exit()
```

### Phase 3: Web Server Configuration

#### 3.1 Nginx Configuration
Create `/etc/nginx/sites-available/reception`:

```nginx
upstream reception_app {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name your-domain.com www.your-domain.com;
    
    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com www.your-domain.com;
    
    # SSL Configuration
    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 10m;
    
    # Security headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Frame-Options "DENY" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    
    # Client body size for uploads
    client_max_body_size 50M;
    
    # Static files
    location /static/ {
        alias /home/reception/app/staticfiles/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
    
    # Media files
    location /media/ {
        alias /home/reception/app/media/;
        expires 7d;
    }
    
    # WebSocket support
    location /ws/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket timeouts
        proxy_connect_timeout 7d;
        proxy_send_timeout 7d;
        proxy_read_timeout 7d;
    }
    
    # Application proxy
    location / {
        proxy_pass http://reception_app;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
}
```

Enable and test:
```bash
sudo ln -s /etc/nginx/sites-available/reception /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### 3.2 SSL Certificate (Let's Encrypt)
```bash
sudo apt-get install -y certbot python3-certbot-nginx
sudo certbot certonly --nginx -d your-domain.com -d www.your-domain.com
sudo certbot renew --dry-run
```

### Phase 4: Application Server Configuration

#### 4.1 Gunicorn Setup
Create `/home/reception/app/gunicorn_config.py`:

```python
import multiprocessing

# Server socket
bind = "127.0.0.1:8000"
backlog = 2048

# Worker processes
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "sync"
worker_connections = 1000
timeout = 30
keepalive = 2

# Server mechanics
daemon = False
pidfile = "/tmp/gunicorn.pid"
umask = 0
user = "reception"
group = "reception"
tmp_upload_dir = None

# Logging
accesslog = "/home/reception/app/logs/access.log"
errorlog = "/home/reception/app/logs/error.log"
loglevel = "info"
access_log_format = '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s"'

# Process naming
proc_name = 'reception_display'

# Server hooks
def post_fork(server, worker):
    server.log.info("Worker spawned (pid: %s)", worker.pid)

def pre_fork(server, worker):
    pass

def pre_exec(server):
    pass

def when_ready(server):
    server.log.info("Gunicorn server is ready. Spawning workers")

def worker_int(worker):
    worker.log.info("worker received INT or QUIT signal")

def worker_abort(worker):
    worker.log.info("worker received SIGABRT signal")
```

#### 4.2 Supervisor Configuration
Create `/etc/supervisor/conf.d/reception.conf`:

```ini
[program:reception-gunicorn]
directory=/home/reception/app
command=/home/reception/app/venv/bin/gunicorn \
    --config gunicorn_config.py \
    reception_system.wsgi:application
user=reception
group=reception
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/home/reception/app/logs/gunicorn.log

[program:reception-daphne]
directory=/home/reception/app
command=/home/reception/app/venv/bin/daphne \
    -b 127.0.0.1 \
    -p 8001 \
    reception_system.asgi:application
user=reception
group=reception
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/home/reception/app/logs/daphne.log

[program:reception-celery]
directory=/home/reception/app
command=/home/reception/app/venv/bin/celery \
    -A reception_system \
    worker \
    --loglevel=info
user=reception
group=reception
autostart=true
autorestart=true
startsecs=10
stopwaitsecs=600
```

Enable supervisor:
```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl status
```

### Phase 5: Redis Configuration

```bash
# Edit Redis config
sudo nano /etc/redis/redis.conf

# Set:
# bind 127.0.0.1
# requirepass <strong-password>
# maxmemory 512mb
# maxmemory-policy allkeys-lru

# Restart Redis
sudo systemctl restart redis-server
sudo systemctl enable redis-server
```

### Phase 6: Backup & Maintenance

#### 6.1 Automated Backups
Create `/home/reception/backup.sh`:

```bash
#!/bin/bash

BACKUP_DIR="/home/reception/backups"
DATE=$(date +%Y%m%d_%H%M%S)
MYSQL_USER="reception_user"
MYSQL_PASSWORD="<password>"
DB_NAME="reception_db"

mkdir -p $BACKUP_DIR

# Database backup
mysqldump -u$MYSQL_USER -p$MYSQL_PASSWORD $DB_NAME | \
    gzip > $BACKUP_DIR/db_backup_$DATE.sql.gz

# Media files backup
tar -czf $BACKUP_DIR/media_backup_$DATE.tar.gz \
    /home/reception/app/media/

# Keep only last 30 days
find $BACKUP_DIR -name "*.gz" -mtime +30 -delete

echo "Backup completed: $DATE"
```

Setup cron job:
```bash
# Run backups daily at 2 AM
crontab -e
0 2 * * * /home/reception/backup.sh >> /var/log/reception_backup.log 2>&1
```

#### 6.2 Log Rotation
Create `/etc/logrotate.d/reception`:

```
/home/reception/app/logs/*.log {
    daily
    missingok
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 reception reception
    sharedscripts
}
```

### Phase 7: Monitoring & Health Checks

#### 7.1 Monitor Services
```bash
# Check application status
sudo supervisorctl status

# Check Nginx
sudo systemctl status nginx

# Check Redis
redis-cli ping

# Check disk space
df -h

# Check memory
free -h

# Monitor logs
tail -f /home/reception/app/logs/reception.log
```

#### 7.2 Health Check Endpoint
```bash
curl https://your-domain.com/health/
```

Expected response:
```json
{
    "status": "ok",
    "database": "healthy",
    "timestamp": "2026-01-28T14:30:00Z"
}
```

### Phase 8: Firewall Configuration

```bash
# UFW firewall
sudo ufw allow 22/tcp     # SSH
sudo ufw allow 80/tcp     # HTTP
sudo ufw allow 443/tcp    # HTTPS
sudo ufw enable
```

---

## 🔐 SECURITY HARDENING

### Critical Settings

1. **SECRET_KEY**: Generate new, keep secret
   ```python
   from django.core.management.utils import get_random_secret_key
   print(get_random_secret_key())
   ```

2. **Database Password**: Use strong, unique password
   ```bash
   openssl rand -hex 32
   ```

3. **Debug Mode**: Must be False
   ```env
   DEBUG=False
   ```

4. **HTTPS**: Always enabled
   ```env
   SECURE_SSL_REDIRECT=True
   SESSION_COOKIE_SECURE=True
   CSRF_COOKIE_SECURE=True
   ```

5. **HSTS**: Enable strict transport security
   ```env
   SECURE_HSTS_SECONDS=31536000
   SECURE_HSTS_INCLUDE_SUBDOMAINS=True
   ```

### Password Policy

- Minimum 8 characters
- Mix of upper, lower, numbers, special characters
- No reuse of last 5 passwords
- Change every 90 days
- Force change on first login

### Regular Security Tasks

- [ ] Weekly: Review audit logs
- [ ] Monthly: Update dependencies
- [ ] Quarterly: Security audit
- [ ] Annually: Penetration testing

---

## 📊 PERFORMANCE TUNING

### Database Optimization
```sql
-- Add indexes
CREATE INDEX idx_client_created_at ON clients_client(created_at);
CREATE INDEX idx_client_is_deleted ON clients_client(is_deleted);
CREATE INDEX idx_auditlog_timestamp ON clients_auditlog(timestamp);

-- Analyze tables
ANALYZE TABLE clients_client;
ANALYZE TABLE clients_auditlog;
```

### Redis Configuration
```bash
# For high traffic:
maxmemory 1gb
maxmemory-policy allkeys-lru
tcp-backlog 511
timeout 0
tcp-keepalive 300
```

### Gunicorn Tuning
- workers = CPU_count * 2 + 1
- worker_class = sync (or gevent for async)
- timeout = 30s for web, 120s for API

---

## 🚨 TROUBLESHOOTING

### WebSocket Connection Issues
```bash
# Check Redis connection
redis-cli ping

# Monitor WebSocket traffic
sudo tcpdump -i lo 'port 6379'

# Check Daphne logs
tail -f /home/reception/app/logs/daphne.log
```

### Database Connection Issues
```bash
# Test MySQL connection
mysql -u reception_user -p -h localhost reception_db -e "SELECT 1;"

# Check MySQL logs
sudo tail -f /var/log/mysql/error.log
```

### High CPU/Memory Usage
```bash
# Find resource hogs
top -u reception

# Check process
ps aux | grep reception

# Restart services
sudo supervisorctl restart reception-gunicorn
sudo supervisorctl restart reception-daphne
```

---

## ✅ POST-DEPLOYMENT VALIDATION

### 1. Functional Tests
- [ ] Login works with correct credentials
- [ ] Form submission creates client record
- [ ] WebSocket updates display in real-time
- [ ] Kiosk mode functions correctly
- [ ] Admin panel accessible
- [ ] Audit logs created

### 2. Security Tests
- [ ] HTTPS enforced
- [ ] DEBUG=False
- [ ] SQL injection attempts blocked
- [ ] XSS attempts blocked
- [ ] CSRF tokens validated

### 3. Performance Tests
- [ ] Page load time < 2s
- [ ] WebSocket latency < 100ms
- [ ] API response time < 200ms
- [ ] Database queries optimized

### 4. Monitoring Setup
- [ ] Error logging working
- [ ] Audit logging working
- [ ] Health check responding
- [ ] Backups scheduled
- [ ] Log rotation active

---

## 📞 SUPPORT & MAINTENANCE

### Daily Checks
```bash
# View dashboard
curl https://your-domain.com/status/

# Check system health
sudo supervisorctl status
df -h
free -h
```

### Weekly Tasks
- Review audit logs
- Verify backups completed
- Check disk space
- Monitor error logs

### Monthly Tasks
- Update Python packages
- Review security logs
- Database optimization
- Performance analysis

### Emergency Procedures
- Database restore from backup
- Application rollback
- Service restart
- Incident reporting

---

## 🎓 TEAM TRAINING

### For Receptionists
- How to use the form
- Common errors
- Refresh display
- Contact support

### For Admins
- User management
- Branding customization
- Backup/restore
- Log review

### For DevOps
- Service management
- Database administration
- Security updates
- Disaster recovery

---

**Deployment Date**: _________________  
**Deployed By**: _________________  
**Version**: 2.0  
**Environment**: Production  

