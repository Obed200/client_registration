#!/usr/bin/env python
"""
Management utility for the Digital Reception Display System
Handles backups, migrations, exports, and other maintenance tasks
"""
import os
import sys
import django
import json
import csv
import shutil
from datetime import datetime, timedelta
from pathlib import Path

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'reception_system.settings_production')
django.setup()

from django.core.management import call_command
from django.conf import settings
from django.utils import timezone
from django.contrib.auth.models import User
from clients.models import Client, AuditLog, BackupLog, UserProfile, BrandingSettings


def backup_database():
    """Create a database backup"""
    print("📦 Creating database backup...")
    
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_dir = Path(settings.BASE_DIR) / 'backups'
    backup_dir.mkdir(exist_ok=True)
    
    if 'sqlite' in settings.DATABASES['default']['ENGINE']:
        # SQLite backup
        db_path = settings.DATABASES['default']['NAME']
        backup_file = backup_dir / f"db_backup_{timestamp}.db"
        shutil.copy2(db_path, backup_file)
        print(f"✅ Backup created: {backup_file}")
        return backup_file
    
    else:
        # MySQL/PostgreSQL backup using dumpdata
        backup_file = backup_dir / f"db_backup_{timestamp}.json"
        with open(backup_file, 'w') as f:
            call_command('dumpdata', '--exclude', 'auth.permission', 
                        '--exclude', 'contenttypes', stdout=f)
        print(f"✅ Backup created: {backup_file}")
        return backup_file


def restore_database(backup_file):
    """Restore from a backup"""
    print(f"🔄 Restoring from {backup_file}...")
    
    if backup_file.endswith('.db'):
        # SQLite restore
        db_path = settings.DATABASES['default']['NAME']
        shutil.copy2(backup_file, db_path)
        print("✅ Database restored from SQLite backup")
    
    else:
        # JSON restore
        call_command('loaddata', backup_file)
        print("✅ Database restored from JSON backup")


def export_csv(output_file=None):
    """Export all clients to CSV"""
    if not output_file:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = f"clients_export_{timestamp}.csv"
    
    print(f"📊 Exporting clients to {output_file}...")
    
    clients = Client.objects.filter(is_deleted=False).values(
        'id', 'names', 'phone', 'product', 'address', 
        'time', 'company', 'created_by__username'
    )
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        fieldnames = ['ID', 'Name', 'Phone', 'Product', 'Address', 'Time', 'Company', 'Created By']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        
        writer.writeheader()
        for client in clients:
            writer.writerow({
                'ID': client['id'],
                'Name': client['names'],
                'Phone': client['phone'],
                'Product': client['product'],
                'Address': client['address'],
                'Time': client['time'],
                'Company': client['company'],
                'Created By': client['created_by__username'] or 'Unknown',
            })
    
    print(f"✅ Exported {clients.count()} clients to {output_file}")


def cleanup_old_data(days=30):
    """Delete clients older than specified days"""
    cutoff_date = timezone.now() - timedelta(days=days)
    count = Client.objects.filter(created_at__lt=cutoff_date).delete()[0]
    print(f"🗑️  Deleted {count} old client records (older than {days} days)")


def create_user(username, email, password, role='receptionist'):
    """Create a new user with role"""
    print(f"👤 Creating user {username} with role {role}...")
    
    user = User.objects.create_user(username=username, email=email, password=password)
    
    profile, created = UserProfile.objects.get_or_create(user=user)
    profile.role = role
    profile.save()
    
    print(f"✅ User created: {username} ({profile.get_role_display()})")


def list_users():
    """List all users and their roles"""
    print("\n👥 Users:")
    print("-" * 60)
    
    users = User.objects.select_related('profile')
    for user in users:
        role = getattr(user.profile, 'role', 'unknown') if hasattr(user, 'profile') else 'N/A'
        print(f"  {user.username:20} | {user.email:30} | {role}")
    
    print("-" * 60)
    print(f"Total users: {users.count()}")


def list_audit_logs(limit=20):
    """Display recent audit logs"""
    print(f"\n📋 Audit Logs (latest {limit}):")
    print("-" * 80)
    
    logs = AuditLog.objects.select_related('user')[:limit]
    for log in logs:
        username = log.user.username if log.user else 'Unknown'
        print(f"  {log.timestamp} | {username:15} | {log.get_action_display():20} | {log.ip_address}")
    
    print("-" * 80)


def reset_password(username, new_password):
    """Reset user password"""
    try:
        user = User.objects.get(username=username)
        user.set_password(new_password)
        user.save()
        print(f"✅ Password reset for {username}")
    except User.DoesNotExist:
        print(f"❌ User {username} not found")


def force_password_change(username):
    """Force user to change password on next login"""
    try:
        user = User.objects.get(username=username)
        profile = user.profile
        profile.force_password_change = True
        profile.save()
        print(f"✅ {username} will be forced to change password on next login")
    except:
        print(f"❌ Error updating {username}")


def setup_branding(company_name, primary_color, secondary_color):
    """Setup branding settings"""
    print(f"🎨 Setting up branding...")
    
    branding, created = BrandingSettings.objects.get_or_create(pk=1)
    branding.company_name = company_name
    branding.primary_color = primary_color
    branding.secondary_color = secondary_color
    branding.save()
    
    print(f"✅ Branding updated: {company_name}")


def migrate_database(db_engine):
    """Migrate from one database to another"""
    if db_engine == 'mysql':
        print("⚠️  Database migration to MySQL not yet automated")
        print("Please follow: UPGRADE_IMPLEMENTATION_GUIDE.md")
    else:
        print(f"⚠️  Migration to {db_engine} requires manual steps")


def migrate_user_profiles():
    """Create UserProfile for all users without one"""
    users_without_profile = User.objects.filter(profile__isnull=True)
    count = 0
    
    for user in users_without_profile:
        if not hasattr(user, 'profile'):
            role = 'admin' if user.is_superuser else 'receptionist'
            UserProfile.objects.create(user=user, role=role)
            count += 1
    
    print(f"✅ Created {count} UserProfile instances")


def main():
    """Command-line interface"""
    if len(sys.argv) < 2:
        print("Digital Reception Display System - Management Utility")
        print("=" * 60)
        print("\nUsage: python manage.py shell < management.py")
        print("\nAvailable commands:")
        print("  backup                  - Create database backup")
        print("  restore <file>          - Restore from backup")
        print("  export [file]           - Export clients to CSV")
        print("  cleanup <days>          - Delete clients older than N days")
        print("  create-user <u> <e> <p> - Create new user")
        print("  list-users              - List all users")
        print("  list-logs [limit]       - Show audit logs")
        print("  reset-pwd <user> <pwd>  - Reset user password")
        print("  force-pwd <user>        - Force password change")
        print("  setup-branding          - Setup company branding")
        print("  migrate-profiles        - Create UserProfiles for all users")
        print("=" * 60)
        return
    
    command = sys.argv[1]
    
    if command == 'backup':
        backup_database()
    
    elif command == 'restore' and len(sys.argv) > 2:
        restore_database(sys.argv[2])
    
    elif command == 'export':
        output = sys.argv[2] if len(sys.argv) > 2 else None
        export_csv(output)
    
    elif command == 'cleanup' and len(sys.argv) > 2:
        cleanup_old_data(int(sys.argv[2]))
    
    elif command == 'create-user' and len(sys.argv) > 4:
        role = sys.argv[5] if len(sys.argv) > 5 else 'receptionist'
        create_user(sys.argv[2], sys.argv[3], sys.argv[4], role)
    
    elif command == 'list-users':
        list_users()
    
    elif command == 'list-logs':
        limit = int(sys.argv[2]) if len(sys.argv) > 2 else 20
        list_audit_logs(limit)
    
    elif command == 'reset-pwd' and len(sys.argv) > 3:
        reset_password(sys.argv[2], sys.argv[3])
    
    elif command == 'force-pwd' and len(sys.argv) > 2:
        force_password_change(sys.argv[2])
    
    elif command == 'setup-branding' and len(sys.argv) > 4:
        setup_branding(sys.argv[2], sys.argv[3], sys.argv[4])
    
    elif command == 'migrate-profiles':
        migrate_user_profiles()
    
    else:
        print(f"❌ Unknown command: {command}")


if __name__ == '__main__':
    main()
