from django import forms
from django.core.exceptions import ValidationError
from .models import Client
import re


class ClientForm(forms.ModelForm):
    """Form for receptionist to enter client information"""
    
    class Meta:
        model = Client
        fields = ['names', 'phone', 'product', 'address', 'company']
        widgets = {
            'names': forms.TextInput(attrs={
                'class': 'form-control form-control-lg',
                'placeholder': 'Enter client full name',
                'required': 'required',
                'autofocus': 'autofocus'
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control form-control-lg',
                'placeholder': 'Enter phone number',
                'type': 'tel',
                'required': 'required'
            }),
            'product': forms.TextInput(attrs={
                'class': 'form-control form-control-lg',
                'placeholder': 'Enter product name',
                'required': 'required'
            }),
            'address': forms.TextInput(attrs={
                'class': 'form-control form-control-lg',
                'placeholder': 'Enter address/district',
                'required': 'required'
            }),
            'company': forms.Select(attrs={
                'class': 'form-control form-control-lg',
                'required': 'required'
            }),
        }
    
    def clean_names(self):
        """Validate client names"""
        names = self.cleaned_data.get('names', '').strip()
        if not names:
            raise ValidationError("Client name is required")
        if len(names) < 2:
            raise ValidationError("Client name must be at least 2 characters")
        if len(names) > 255:
            raise ValidationError("Client name is too long")
        return names
    
    def clean_phone(self):
        """Validate phone number"""
        phone = self.cleaned_data.get('phone', '').strip()
        if not phone:
            raise ValidationError("Phone number is required")
        # Remove common phone formatting characters
        cleaned_phone = re.sub(r'[\s\-\(\)\.]+', '', phone)
        if not cleaned_phone.isdigit() or len(cleaned_phone) < 7:
            raise ValidationError("Please enter a valid phone number")
        return phone
    
    def clean_product(self):
        """Validate product name"""
        product = self.cleaned_data.get('product', '').strip()
        if not product:
            raise ValidationError("Product name is required")
        if len(product) < 2:
            raise ValidationError("Product name must be at least 2 characters")
        return product
    
    def clean_address(self):
        """Validate address"""
        address = self.cleaned_data.get('address', '').strip()
        if not address:
            raise ValidationError("Address/district is required")
        if len(address) < 2:
            raise ValidationError("Address must be at least 2 characters")
        return address
