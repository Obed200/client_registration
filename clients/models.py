from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import logging

logger = logging.getLogger('clients')

# ========================================
# USER ROLES
# ========================================
class UserProfile(models.Model):
    """Extended user profile with role-based access control"""
    
    ROLE_CHOICES = [
        ('admin', 'Administrator'),
        ('receptionist', 'Receptionist'),
        ('viewer', 'Viewer (TV Display)'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='receptionist')
    company = models.CharField(max_length=255, default='BuySellRent')
    is_active = models.BooleanField(default=True)
    force_password_change = models.BooleanField(default=False, help_text="Force user to change password on next login")
    last_password_change = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = "User Profiles"
    
    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"
    
    def save(self, *args, **kwargs):
        # Log user profile changes
        if self.pk:
            logger.info(f"UserProfile updated: {self.user.username}")
        super().save(*args, **kwargs)


# ========================================
# CLIENT MODEL (ENHANCED)
# ========================================
class Client(models.Model):
    """Model to store client information for reception display"""
    COMPANY_CHOICES = [
        ('buysellorrent', 'BuySellRent'),
        ('realestate', 'Real Estate'),
        ('other', 'Other'),
    ]
    
    names = models.CharField(max_length=255, help_text="Client full name")
    phone = models.CharField(max_length=20, help_text="Client phone number")
    product = models.CharField(max_length=255, help_text="Product name")
    address = models.CharField(max_length=255, help_text="Client address/district")
    time = models.DateTimeField(auto_now_add=True, help_text="Check-in time")
    message = models.CharField(
        max_length=500,
        default="Welcome to our company! We're excited to serve you.",
        help_text="Welcome message template"
    )
    company = models.CharField(
        max_length=50,
        choices=COMPANY_CHOICES,
        default='buysellorrent'
    )
    is_displayed = models.BooleanField(default=False, help_text="Whether this client is currently displayed")
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='clients_created')
    created_at = models.DateTimeField(auto_now_add=True)
    is_deleted = models.BooleanField(default=False)  # Soft delete
    
    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = "Clients"
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['is_displayed']),
        ]
    
    def __str__(self):
        return f"{self.names} - {self.time.strftime('%Y-%m-%d %H:%M:%S')}"
    
    @property
    def formatted_time(self):
        """Return formatted time for display"""
        return self.time.strftime('%H:%M:%S')
    
    @property
    def welcome_message(self):
        """Return personalized welcome message"""
        return f"Welcome {self.names}! {self.message}"
    
    def save(self, *args, **kwargs):
        # Log client creation
        if not self.pk:
            logger.info(f"New client created: {self.names} by {self.created_by.username if self.created_by else 'Unknown'}")
        super().save(*args, **kwargs)


# ========================================
# BRANDING MODEL
# ========================================
class BrandingSettings(models.Model):
    """Store company branding and display settings"""
    
    company_name = models.CharField(max_length=255, default='BuySellRent')
    logo = models.ImageField(upload_to='branding/', null=True, blank=True, help_text="Company logo")
    primary_color = models.CharField(max_length=7, default='#2c3e50', help_text="Primary color (hex)")
    secondary_color = models.CharField(max_length=7, default='#e74c3c', help_text="Secondary color (hex)")
    welcome_message = models.TextField(
        default="Welcome! We're excited to serve you.",
        help_text="Default welcome message for all clients"
    )
    display_refresh_interval = models.IntegerField(default=3000, help_text="Display refresh interval in milliseconds")
    enable_kiosk_mode = models.BooleanField(default=True)
    kiosk_auto_fullscreen = models.BooleanField(default=True)
    timezone = models.CharField(max_length=50, default='UTC')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = "Branding Settings"
    
    def __str__(self):
        return f"{self.company_name} - Branding"


# ========================================
# AUDIT LOG MODEL
# ========================================
class AuditLog(models.Model):
    """Log all user actions for security and compliance"""
    
    ACTION_CHOICES = [
        ('login', 'User Login'),
        ('logout', 'User Logout'),
        ('create_client', 'Create Client'),
        ('update_client', 'Update Client'),
        ('delete_client', 'Delete Client'),
        ('view_list', 'View Client List'),
        ('admin_access', 'Admin Panel Access'),
        ('change_password', 'Change Password'),
        ('export_data', 'Export Data'),
        ('backup', 'Database Backup'),
        ('other', 'Other'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=50, choices=ACTION_CHOICES)
    description = models.TextField(blank=True)
    ip_address = models.CharField(max_length=45, blank=True)  # IPv6 support
    user_agent = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True, db_index=True)
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name_plural = "Audit Logs"
        indexes = [
            models.Index(fields=['-timestamp']),
            models.Index(fields=['user', '-timestamp']),
            models.Index(fields=['action', '-timestamp']),
        ]
    
    def __str__(self):
        return f"{self.get_action_display()} - {self.user.username if self.user else 'Unknown'} - {self.timestamp}"


# ========================================
# BACKUP LOG MODEL
# ========================================
class BackupLog(models.Model):
    """Track database backups"""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('success', 'Success'),
        ('failed', 'Failed'),
    ]
    
    backup_file = models.FileField(upload_to='backups/')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    file_size = models.BigIntegerField(default=0, help_text="Backup file size in bytes")
    backup_type = models.CharField(
        max_length=50,
        choices=[('full', 'Full Backup'), ('incremental', 'Incremental Backup')],
        default='full'
    )
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    
    class Meta:
        ordering = ['-started_at']
        verbose_name_plural = "Backup Logs"
    
    def __str__(self):
        return f"Backup - {self.get_status_display()} - {self.started_at}"
