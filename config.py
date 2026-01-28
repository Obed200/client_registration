# Project Configuration File

# System Settings
SYSTEM_NAME = "BuySellRent Digital Reception Display System"
VERSION = "1.0.0"
CREATED_DATE = "2026-01-28"

# Company Information
COMPANY_NAME = "BuySellRent"
COMPANY_LOGO = "🏢"

# Default Credentials (CHANGE THESE IN PRODUCTION!)
DEFAULT_ADMIN_USERNAME = "admin"
DEFAULT_ADMIN_PASSWORD = "admin123"
DEFAULT_ADMIN_EMAIL = "admin@example.com"

# Server Configuration
DEBUG_MODE = True  # Set to False in production
SERVER_HOST = "127.0.0.1"
SERVER_PORT = 8000
ALLOWED_HOSTS = "*"  # Change in production

# Database Configuration
DATABASE_TYPE = "sqlite"  # Options: sqlite, mysql, postgresql
DATABASE_NAME = "db.sqlite3"
DATABASE_USER = ""
DATABASE_PASSWORD = ""
DATABASE_HOST = "localhost"
DATABASE_PORT = ""

# Display Settings
TV_REFRESH_INTERVAL_MS = 3000  # 3 seconds
WELCOME_MESSAGE_TEMPLATE = "Welcome to our company! We're excited to serve you."
AUTO_CLEAR_AFTER_SECONDS = None  # Set to number to auto-clear (e.g., 60)

# Receptionist Form Settings
FORM_TIMEOUT_REDIRECT_SECONDS = 5
FORM_RECENT_ENTRIES_COUNT = 5

# API Settings
API_RATE_LIMIT = None  # Set to limit requests (e.g., "10/hour")
ENABLE_CORS = False
CORS_ALLOWED_ORIGINS = []

# Logging
LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_FILE = "logs/reception_system.log"

# Features
ENABLE_WEBSOCKET_UPDATES = False  # Requires Django Channels
ENABLE_WEATHER_WIDGET = False
ENABLE_ANALYTICS = False
ENABLE_NOTIFICATIONS = False

# Timezone
TIME_ZONE = "UTC"  # Change to your timezone: "US/Eastern", "US/Pacific", etc.

# Language
LANGUAGE_CODE = "en-us"

# File Upload Settings
MAX_UPLOAD_SIZE_MB = 5
ALLOWED_FILE_TYPES = ["jpg", "jpeg", "png", "gif", "pdf"]

# Email Configuration (for future use)
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
EMAIL_HOST = ""
EMAIL_PORT = ""
EMAIL_USER = ""
EMAIL_PASSWORD = ""

# Security Settings
CSRF_ENABLED = True
HTTPS_ONLY = False  # Set to True in production
SECURE_COOKIES = False  # Set to True in production

# Custom Messages
EMPTY_STATE_MESSAGE = "Welcome to BuySellRent. Receptionist, please register a new client."
SUCCESS_REDIRECT_MESSAGE = "Client information saved and displayed successfully!"

# Sample Data
LOAD_SAMPLE_DATA_ON_INIT = False

# Backup Settings
AUTO_BACKUP_ENABLED = False
AUTO_BACKUP_INTERVAL_DAYS = 7
BACKUP_RETENTION_DAYS = 30

# UI Customization
PRIMARY_COLOR = "#2c3e50"
SUCCESS_COLOR = "#27ae60"
ACCENT_COLOR = "#e74c3c"
FONT_FAMILY = "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif"

# Advanced Features
ENABLE_CLIENT_HISTORY = True
ENABLE_EXPORT_FUNCTIONALITY = True
ENABLE_ADMIN_PANEL = True
ENABLE_API_ENDPOINTS = True

print(f"✓ {SYSTEM_NAME} v{VERSION}")
print(f"✓ Company: {COMPANY_NAME}")
print(f"✓ Debug Mode: {DEBUG_MODE}")
print(f"✓ Database: {DATABASE_TYPE}")
