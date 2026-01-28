# SECURITY HARDENING GUIDE
## Digital Reception Display System v2.0

---

## 🔒 SECURITY OVERVIEW

This guide provides comprehensive security measures for production deployment.

### Risk Assessment Matrix

| Risk | Severity | Mitigation |
|------|----------|-----------|
| SQL Injection | Critical | Django ORM, Parameterized queries |
| XSS Attacks | Critical | Template escaping, CSP headers |
| CSRF | High | CSRF tokens, SameSite cookies |
| Brute Force Login | High | Rate limiting, Account lockout |
| Session Hijacking | High | HTTPS, Secure cookies, HSTS |
| Data Breach | Critical | Encryption at rest, Access control |
| DDoS | Medium | Rate limiting, WAF, CDN |
| Privilege Escalation | High | Role-based access, Audit logs |

---

## 🛡️ IMPLEMENTATION CHECKLIST

### 1. AUTHENTICATION & AUTHORIZATION

#### 1.1 Password Security
```python
# settings_production.py

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
        'OPTIONS': {
            'min_length': 12,  # Enforce strong passwords
        }
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]
```

#### 1.2 Force Password Change on First Login
```python
# clients/views.py

def require_password_change(request):
    """Middleware to check if password change required"""
    if request.user.is_authenticated:
        try:
            if request.user.profile.force_password_change:
                if request.path not in ['/change-password/', '/logout/']:
                    return redirect('change_password_required')
        except:
            pass
    return None
```

#### 1.3 Account Lockout Policy
```python
# clients/security.py

from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta

MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_DURATION = timedelta(minutes=15)

def check_login_attempts(username):
    """Check if account should be locked"""
    from clients.models import AuditLog
    
    now = timezone.now()
    cutoff = now - LOCKOUT_DURATION
    
    failed_attempts = AuditLog.objects.filter(
        action='login_failed',
        description__contains=username,
        timestamp__gte=cutoff
    ).count()
    
    return failed_attempts >= MAX_LOGIN_ATTEMPTS

def lock_account(user):
    """Lock user account after failed attempts"""
    user.is_active = False
    user.save()
    # Send email notification
```

#### 1.4 Role-Based Access Control
```python
# clients/permissions.py

from django.contrib.auth.decorators import user_passes_test

def admin_only(function):
    """Decorator to restrict to admins"""
    def wrap(request, *args, **kwargs):
        if request.user.is_authenticated:
            if request.user.profile.role == 'admin':
                return function(request, *args, **kwargs)
        return redirect('login')
    return wrap

def receptionist_or_admin(function):
    """Decorator to restrict to receptionist and admin"""
    def wrap(request, *args, **kwargs):
        if request.user.is_authenticated:
            role = request.user.profile.role
            if role in ['receptionist', 'admin']:
                return function(request, *args, **kwargs)
        return redirect('login')
    return wrap

def viewer_only(function):
    """Decorator for TV display viewers"""
    def wrap(request, *args, **kwargs):
        if request.user.is_authenticated:
            role = request.user.profile.role
            if role in ['viewer', 'admin']:
                return function(request, *args, **kwargs)
        return redirect('login')
    return wrap
```

### 2. TRANSPORT SECURITY

#### 2.1 HTTPS/TLS Configuration
```python
# .env production
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
SECURE_HSTS_SECONDS=31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS=True
SECURE_HSTS_PRELOAD=True
SECURE_BROWSER_XSS_FILTER=True
SECURE_CONTENT_SECURITY_POLICY={
    'default-src': ("'self'",),
    'script-src': ("'self'", "'unsafe-inline'"),
    'style-src': ("'self'", "'unsafe-inline'"),
    'img-src': ("'self'", "data:"),
}
```

#### 2.2 Security Headers Middleware
```python
# clients/security_headers.py

class SecurityHeadersMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        response = self.get_response(request)
        
        # Prevent MIME sniffing
        response['X-Content-Type-Options'] = 'nosniff'
        
        # XSS Filter
        response['X-XSS-Protection'] = '1; mode=block'
        
        # Clickjacking protection
        response['X-Frame-Options'] = 'DENY'
        
        # Referrer policy
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        # Content Security Policy
        response['Content-Security-Policy'] = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' cdn.jsdelivr.net; "
            "style-src 'self' 'unsafe-inline' cdn.jsdelivr.net; "
            "img-src 'self' data: https:; "
            "font-src 'self' data:; "
            "connect-src 'self' ws: wss:;"
        )
        
        # Feature policy
        response['Permissions-Policy'] = (
            'accelerometer=(), camera=(), geolocation=(), '
            'gyroscope=(), magnetometer=(), microphone=(), '
            'payment=(), usb=()'
        )
        
        return response
```

### 3. DATA PROTECTION

#### 3.1 Database Encryption
```python
# For sensitive fields, use encryption

from django.db import models
from cryptography.fernet import Fernet
from django.conf import settings

class EncryptedField(models.TextField):
    """Field that encrypts data at rest"""
    
    def get_prep_value(self, value):
        if value:
            cipher = Fernet(settings.ENCRYPTION_KEY)
            return cipher.encrypt(value.encode()).decode()
        return value
    
    def from_db_value(self, value, expression, connection):
        if value:
            cipher = Fernet(settings.ENCRYPTION_KEY)
            return cipher.decrypt(value.encode()).decode()
        return value
```

#### 3.2 Audit Logging
```python
# models.py - All changes logged

class AuditLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=50, db_index=True)
    description = models.TextField()
    ip_address = models.CharField(max_length=45)  # IPv6 support
    user_agent = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['-timestamp']),
            models.Index(fields=['user', '-timestamp']),
            models.Index(fields=['action', '-timestamp']),
        ]

# All critical actions logged:
# - User login/logout
# - Client creation/modification/deletion
# - Admin access
# - Password changes
# - Permission changes
# - Backup operations
```

#### 3.3 Access Control
```python
# Implement principle of least privilege

@admin_only
def delete_client(request, client_id):
    """Only admins can delete"""
    client = Client.objects.get(id=client_id)
    
    # Log the action
    AuditLog.objects.create(
        user=request.user,
        action='delete_client',
        description=f"Deleted client: {client.names}",
        ip_address=get_client_ip(request),
    )
    
    client.is_deleted = True
    client.save()
```

### 4. INPUT VALIDATION & SANITIZATION

#### 4.1 Form Validation
```python
# clients/forms.py

import re
from django import forms
from .models import Client

class ClientForm(forms.ModelForm):
    def clean_phone(self):
        phone = self.cleaned_data.get('phone')
        # Remove formatting
        phone_digits = re.sub(r'[\s\-\(\)\.]+', '', phone)
        
        # Validate format
        if not re.match(r'^\+?1?\d{10,}$', phone_digits):
            raise forms.ValidationError("Invalid phone format")
        
        if len(phone_digits) < 10:
            raise forms.ValidationError("Phone must be at least 10 digits")
        
        return phone
    
    def clean_names(self):
        names = self.cleaned_data.get('names')
        
        # Prevent SQL injection
        if any(char in names for char in ["'", '"', '--', '/*', '*/', 'xp_', 'sp_']):
            raise forms.ValidationError("Invalid characters in name")
        
        # Length check
        if len(names) < 2 or len(names) > 255:
            raise forms.ValidationError("Name must be 2-255 characters")
        
        return names
    
    def clean_product(self):
        product = self.cleaned_data.get('product')
        
        # HTML/script tags
        if any(tag in product.lower() for tag in ['<script', '<iframe', 'javascript:', 'onerror']):
            raise forms.ValidationError("Invalid characters detected")
        
        return product
    
    class Meta:
        model = Client
        fields = ['names', 'phone', 'product', 'address', 'company']
```

#### 4.2 Output Escaping
```html
<!-- All user input auto-escaped in templates -->
<div class="client-name">{{ client.names }}</div>

<!-- For HTML-safe content, mark explicitly -->
<div class="description">{{ description|safe }}</div>

<!-- Use template filters for safety -->
<a href="{% url 'view_client' client.id %}">View</a>
```

### 5. CSRF & SECURITY TOKENS

#### 5.1 CSRF Protection
```python
# Enabled by default in middleware
# All POST requests require CSRF token

# settings_production.py
CSRF_COOKIE_SECURE = True
CSRF_COOKIE_HTTPONLY = True
CSRF_TRUSTED_ORIGINS = [
    'https://your-domain.com',
    'https://*.your-domain.com',
]

CSRF_FAILURE_VIEW = 'clients.views.csrf_failure'
```

#### 5.2 CSRF in Templates
```html
<!-- Add CSRF token to all forms -->
<form method="POST" action="/form/">
    {% csrf_token %}
    <!-- form fields -->
</form>

<!-- AJAX requests -->
<script>
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

const csrftoken = getCookie('csrftoken');
fetch('/api/endpoint/', {
    method: 'POST',
    headers: {
        'X-CSRFToken': csrftoken,
    },
    body: JSON.stringify(data)
});
</script>
```

### 6. RATE LIMITING

#### 6.1 Login Rate Limiting
```python
# clients/throttling.py

from django.views.decorators.cache import cache_page
from django.core.cache import cache
from django.http import HttpResponseTooManyRequests

def rate_limit_login(function):
    def wrapper(request, *args, **kwargs):
        username = request.POST.get('username', '')
        ip = get_client_ip(request)
        
        cache_key = f"login_attempts:{username}:{ip}"
        attempts = cache.get(cache_key, 0)
        
        if attempts > 5:
            # Lock for 15 minutes
            return HttpResponseTooManyRequests(
                "Too many login attempts. Try again in 15 minutes."
            )
        
        try:
            response = function(request, *args, **kwargs)
            cache.set(cache_key, attempts + 1, 900)  # 15 minutes
            return response
        except:
            cache.set(cache_key, attempts + 1, 900)
            raise
    
    return wrapper
```

#### 6.2 API Rate Limiting
```python
# settings_production.py
REST_FRAMEWORK = {
    'DEFAULT_THROTTLE_CLASSES': [
        'rest_framework.throttling.AnonRateThrottle',
        'rest_framework.throttling.UserRateThrottle'
    ],
    'DEFAULT_THROTTLE_RATES': {
        'anon': '100/hour',
        'user': '1000/hour'
    }
}
```

### 7. SECRETS MANAGEMENT

#### 7.1 Environment Variables
```bash
# NEVER commit to version control
# Use .env file (in .gitignore)

# settings_production.py
from decouple import config

SECRET_KEY = config('SECRET_KEY')  # Must be 50+ chars
DEBUG = config('DEBUG', default=False, cast=bool)
ALLOWED_HOSTS = config('ALLOWED_HOSTS', cast=Csv())
DB_PASSWORD = config('DB_PASSWORD')
```

#### 7.2 Secret Rotation
```bash
# Rotate secrets monthly
# 1. Generate new secret
from django.core.management.utils import get_random_secret_key
print(get_random_secret_key())

# 2. Update .env
# 3. Restart application
# 4. Monitor logs for errors
```

### 8. DATABASE SECURITY

#### 8.1 Backup Encryption
```bash
# Encrypt backups
gpg --symmetric --cipher-algo AES256 backup.sql

# Restore encrypted backup
gpg --decrypt backup.sql.gpg > backup.sql
```

#### 8.2 Database Hardening
```sql
-- Create dedicated user with limited privileges
CREATE USER 'app_user'@'localhost' IDENTIFIED BY 'strong_password';

-- Grant only necessary privileges
GRANT SELECT, INSERT, UPDATE ON reception_db.* TO 'app_user'@'localhost';

-- Revoke dangerous privileges
REVOKE FILE, PROCESS, RELOAD, SHUTDOWN ON *.* FROM 'app_user'@'localhost';

-- Encrypt connections
GRANT USAGE ON *.* TO 'app_user'@'localhost' REQUIRE SSL;

-- Set password expiration
ALTER USER 'app_user'@'localhost' PASSWORD EXPIRE INTERVAL 90 DAY;
```

#### 8.3 Query Logging
```sql
-- Enable slow query logging
SET GLOBAL slow_query_log='ON';
SET GLOBAL long_query_time=1;

-- Log all queries (development only)
SET GLOBAL general_log='ON';
```

### 9. LOGGING & MONITORING

#### 9.1 Structured Logging
```python
# settings_production.py
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'json': {
            '()': 'pythonjsonlogger.jsonlogger.JsonFormatter',
            'format': '%(timestamp)s %(level)s %(name)s %(message)s'
        },
    },
    'handlers': {
        'security_file': {
            'level': 'WARNING',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': 'logs/security.log',
            'maxBytes': 10485760,  # 10MB
            'backupCount': 10,
            'formatter': 'json',
        },
        'audit_file': {
            'level': 'INFO',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': 'logs/audit.log',
            'maxBytes': 10485760,
            'backupCount': 20,
            'formatter': 'json',
        },
    },
    'loggers': {
        'django.security': {
            'handlers': ['security_file'],
            'level': 'INFO',
            'propagate': False,
        },
        'audit': {
            'handlers': ['audit_file'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}
```

#### 9.2 Log Monitoring
```bash
# Monitor suspicious activities
grep -i "failed" logs/security.log
grep -i "unauthorized" logs/security.log

# Check audit trail
tail -f logs/audit.log
```

### 10. INCIDENT RESPONSE

#### 10.1 Breach Detection
```bash
# 1. Check audit logs for unauthorized access
SELECT * FROM clients_auditlog
WHERE action = 'login' AND timestamp > DATE_SUB(NOW(), INTERVAL 1 HOUR);

# 2. Review failed login attempts
SELECT * FROM clients_auditlog
WHERE action = 'login_failed' AND timestamp > DATE_SUB(NOW(), INTERVAL 24 HOUR);

# 3. Check for unusual queries
grep "DROP\|DELETE\|TRUNCATE" logs/audit.log
```

#### 10.2 Incident Response Plan
1. **Immediate**: Take affected system offline
2. **Investigation**: Check logs, identify scope
3. **Mitigation**: Revoke compromised credentials, patch vulnerabilities
4. **Recovery**: Restore from clean backup
5. **Communication**: Notify stakeholders
6. **Documentation**: Document incident details

---

## ✅ SECURITY CHECKLIST

- [ ] DEBUG = False
- [ ] SECRET_KEY is random and >50 chars
- [ ] HTTPS enforced
- [ ] HSTS enabled (min 1 year)
- [ ] Security headers configured
- [ ] CSRF tokens implemented
- [ ] Input validation on all forms
- [ ] Output escaping in templates
- [ ] Database backups encrypted
- [ ] Audit logging enabled
- [ ] Rate limiting implemented
- [ ] Firewall configured
- [ ] Regular security updates
- [ ] Password policy enforced
- [ ] MFA considered (future)
- [ ] Regular penetration testing

---

## 📞 SECURITY CONTACTS

- Security Team: security@yourdomain.com
- Emergency: security-emergency@yourdomain.com
- Incident Response: incident-response@yourdomain.com

---

**Last Updated**: January 28, 2026  
**Version**: 2.0  
**Classification**: Confidential

