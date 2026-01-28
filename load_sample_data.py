"""
Load sample client data for demonstration purposes
Run with: python manage.py shell < load_sample_data.py
Or: python load_sample_data.py
"""

import os
import django
from datetime import datetime, timedelta

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'reception_system.settings')
django.setup()

from clients.models import Client

# Sample data
sample_clients = [
    {
        'names': 'John Smith',
        'phone': '555-0101',
        'product': 'Luxury Apartment',
        'address': 'Manhattan, New York',
        'company': 'buysellorrent',
    },
    {
        'names': 'Maria Garcia',
        'phone': '555-0102',
        'product': 'Commercial Space',
        'address': 'Downtown, Los Angeles',
        'company': 'buysellorrent',
    },
    {
        'names': 'James Johnson',
        'phone': '555-0103',
        'product': 'Residential Villa',
        'address': 'Beverly Hills, California',
        'company': 'buysellorrent',
    },
    {
        'names': 'Sarah Chen',
        'phone': '555-0104',
        'product': 'Office Suite',
        'address': 'Financial District, Toronto',
        'company': 'buysellorrent',
    },
    {
        'names': 'Michael Brown',
        'phone': '555-0105',
        'product': 'Vacation Home',
        'address': 'Miami Beach, Florida',
        'company': 'buysellorrent',
    },
]

def load_sample_data():
    """Load sample client data"""
    print("Loading sample client data...")
    
    # Clear existing data (optional)
    # Client.objects.all().delete()
    
    for i, client_data in enumerate(sample_clients):
        try:
            client = Client.objects.create(**client_data)
            print(f"✓ Created client {i+1}: {client.names}")
        except Exception as e:
            print(f"✗ Error creating client {i+1}: {e}")
    
    print(f"\n✓ Successfully loaded {Client.objects.count()} total clients")

if __name__ == '__main__':
    load_sample_data()
