#!/usr/bin/env python
"""
System Health Check & Test Script
Run with: python test_system.py
"""

import os
import sys
import django
from pathlib import Path

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'reception_system.settings')
django.setup()

from django.test.utils import setup_test_environment, teardown_test_environment
from django.test import Client
from clients.models import Client as ClientModel
from django.contrib.auth.models import User


class SystemTest:
    """Comprehensive system testing"""

    def __init__(self):
        self.client = Client()
        self.passed = 0
        self.failed = 0
        self.print_header()

    def print_header(self):
        print("\n" + "="*60)
        print("  BuySellRent Reception System - Health Check")
        print("="*60 + "\n")

    def test_database(self):
        """Test database connection and models"""
        print("🔍 Testing Database Connection...")
        try:
            # Count existing clients
            count = ClientModel.objects.count()
            print(f"   ✓ Database connected, {count} clients found")
            self.passed += 1
            return True
        except Exception as e:
            print(f"   ✗ Database error: {e}")
            self.failed += 1
            return False

    def test_admin_user(self):
        """Test admin user exists"""
        print("\n🔍 Testing Admin User...")
        try:
            admin = User.objects.get(username='admin')
            print(f"   ✓ Admin user found: {admin.username}")
            self.passed += 1
            return True
        except User.DoesNotExist:
            print("   ✗ Admin user not found")
            self.failed += 1
            return False
        except Exception as e:
            print(f"   ✗ Error: {e}")
            self.failed += 1
            return False

    def test_home_page(self):
        """Test home page loads"""
        print("\n🔍 Testing Home Page (Redirect)...")
        try:
            response = self.client.get('/')
            if response.status_code == 302:  # Redirect
                print(f"   ✓ Home page redirects correctly (status: {response.status_code})")
                self.passed += 1
                return True
            else:
                print(f"   ✗ Unexpected status code: {response.status_code}")
                self.failed += 1
                return False
        except Exception as e:
            print(f"   ✗ Error: {e}")
            self.failed += 1
            return False

    def test_form_page(self):
        """Test receptionist form page loads"""
        print("\n🔍 Testing Receptionist Form Page...")
        try:
            response = self.client.get('/form/')
            if response.status_code == 200:
                if 'form' in response.context:
                    print(f"   ✓ Form page loads correctly (status: 200)")
                    self.passed += 1
                    return True
                else:
                    print("   ✗ Form not found in context")
                    self.failed += 1
                    return False
            else:
                print(f"   ✗ Unexpected status code: {response.status_code}")
                self.failed += 1
                return False
        except Exception as e:
            print(f"   ✗ Error: {e}")
            self.failed += 1
            return False

    def test_display_page(self):
        """Test display dashboard page loads"""
        print("\n🔍 Testing Display Dashboard Page...")
        try:
            response = self.client.get('/display/')
            if response.status_code == 200:
                print(f"   ✓ Display page loads correctly (status: 200)")
                self.passed += 1
                return True
            else:
                print(f"   ✗ Unexpected status code: {response.status_code}")
                self.failed += 1
                return False
        except Exception as e:
            print(f"   ✗ Error: {e}")
            self.failed += 1
            return False

    def test_clients_list_page(self):
        """Test clients list page loads"""
        print("\n🔍 Testing Clients List Page...")
        try:
            response = self.client.get('/list/')
            if response.status_code == 200:
                print(f"   ✓ Clients list page loads correctly (status: 200)")
                self.passed += 1
                return True
            else:
                print(f"   ✗ Unexpected status code: {response.status_code}")
                self.failed += 1
                return False
        except Exception as e:
            print(f"   ✗ Error: {e}")
            self.failed += 1
            return False

    def test_api_latest_client(self):
        """Test API endpoint for latest client"""
        print("\n🔍 Testing API: /api/latest-client/...")
        try:
            response = self.client.get('/api/latest-client/')
            if response.status_code == 200:
                import json
                data = json.loads(response.content)
                if 'exists' in data:
                    print(f"   ✓ API endpoint works (status: 200)")
                    if data['exists']:
                        print(f"      Client found: {data.get('names')}")
                    else:
                        print(f"      No clients in database")
                    self.passed += 1
                    return True
                else:
                    print("   ✗ Invalid API response format")
                    self.failed += 1
                    return False
            else:
                print(f"   ✗ Unexpected status code: {response.status_code}")
                self.failed += 1
                return False
        except Exception as e:
            print(f"   ✗ Error: {e}")
            self.failed += 1
            return False

    def test_api_clients_list(self):
        """Test API endpoint for clients list"""
        print("\n🔍 Testing API: /api/clients/...")
        try:
            response = self.client.get('/api/clients/?limit=5')
            if response.status_code == 200:
                import json
                data = json.loads(response.content)
                if 'clients' in data:
                    count = len(data['clients'])
                    print(f"   ✓ API endpoint works (status: 200)")
                    print(f"      Clients found: {count}")
                    self.passed += 1
                    return True
                else:
                    print("   ✗ Invalid API response format")
                    self.failed += 1
                    return False
            else:
                print(f"   ✗ Unexpected status code: {response.status_code}")
                self.failed += 1
                return False
        except Exception as e:
            print(f"   ✗ Error: {e}")
            self.failed += 1
            return False

    def test_create_client(self):
        """Test creating a client via form"""
        print("\n🔍 Testing Client Creation...")
        try:
            test_data = {
                'names': 'Test Client',
                'phone': '555-1234',
                'product': 'Test Property',
                'address': 'Test Address',
                'company': 'buysellorrent',
                'csrfmiddlewaretoken': self.client.get('/form/').cookies['csrftoken'].value,
            }
            response = self.client.post('/form/', test_data, follow=True)
            if response.status_code == 200:
                # Check if client was created
                client = ClientModel.objects.filter(names='Test Client').first()
                if client:
                    print(f"   ✓ Client created successfully")
                    print(f"      ID: {client.id}, Name: {client.names}")
                    self.passed += 1
                    # Clean up
                    client.delete()
                    return True
                else:
                    print("   ✗ Client creation failed")
                    self.failed += 1
                    return False
            else:
                print(f"   ✗ Unexpected status code: {response.status_code}")
                self.failed += 1
                return False
        except Exception as e:
            print(f"   ✗ Error: {e}")
            self.failed += 1
            return False

    def test_admin_panel(self):
        """Test admin panel access"""
        print("\n🔍 Testing Admin Panel Access...")
        try:
            response = self.client.get('/admin/')
            # Should redirect to login or show login form
            if response.status_code in [200, 302]:
                print(f"   ✓ Admin panel accessible (status: {response.status_code})")
                self.passed += 1
                return True
            else:
                print(f"   ✗ Unexpected status code: {response.status_code}")
                self.failed += 1
                return False
        except Exception as e:
            print(f"   ✗ Error: {e}")
            self.failed += 1
            return False

    def test_model_methods(self):
        """Test Client model methods"""
        print("\n🔍 Testing Client Model Methods...")
        try:
            client = ClientModel.objects.create(
                names='Method Test',
                phone='555-9999',
                product='Test',
                address='Test Address',
            )
            
            # Test formatted_time property
            formatted = client.formatted_time
            if formatted and ':' in formatted:
                print(f"   ✓ formatted_time works: {formatted}")
            else:
                raise ValueError("formatted_time failed")
            
            # Test welcome_message property
            welcome = client.welcome_message
            if 'Method Test' in welcome:
                print(f"   ✓ welcome_message works")
            else:
                raise ValueError("welcome_message failed")
            
            # Test __str__ method
            str_repr = str(client)
            if 'Method Test' in str_repr:
                print(f"   ✓ __str__ works: {str_repr[:50]}...")
            else:
                raise ValueError("__str__ failed")
            
            self.passed += 1
            client.delete()  # Clean up
            return True
        except Exception as e:
            print(f"   ✗ Error: {e}")
            self.failed += 1
            return False

    def run_all_tests(self):
        """Run all tests"""
        self.test_database()
        self.test_admin_user()
        self.test_home_page()
        self.test_form_page()
        self.test_display_page()
        self.test_clients_list_page()
        self.test_api_latest_client()
        self.test_api_clients_list()
        self.test_model_methods()
        self.test_admin_panel()
        self.test_create_client()

    def print_summary(self):
        """Print test summary"""
        total = self.passed + self.failed
        print("\n" + "="*60)
        print("  Test Summary")
        print("="*60)
        print(f"\nTotal Tests: {total}")
        print(f"✓ Passed: {self.passed}")
        print(f"✗ Failed: {self.failed}")
        
        if self.failed == 0:
            print("\n🎉 All tests passed! System is healthy.")
        else:
            print(f"\n⚠️  {self.failed} test(s) failed. Check the output above.")
        
        print("\n" + "="*60 + "\n")

        return self.failed == 0


if __name__ == '__main__':
    setup_test_environment()
    
    tester = SystemTest()
    tester.run_all_tests()
    success = tester.print_summary()
    
    teardown_test_environment()
    
    sys.exit(0 if success else 1)
