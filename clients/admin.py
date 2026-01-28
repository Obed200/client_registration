from django.contrib import admin
from .models import Client


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('names', 'phone', 'product', 'address', 'company', 'formatted_time', 'is_displayed')
    list_filter = ('company', 'created_at')
    search_fields = ('names', 'phone', 'product', 'address')
    readonly_fields = ('time', 'created_at', 'formatted_time')
    fieldsets = (
        ('Client Information', {
            'fields': ('names', 'phone', 'product', 'address')
        }),
        ('Company & Status', {
            'fields': ('company', 'is_displayed')
        }),
        ('Message', {
            'fields': ('message',)
        }),
        ('Timestamps', {
            'fields': ('time', 'created_at'),
            'classes': ('collapse',)
        }),
    )
    
    def has_delete_permission(self, request):
        """Prevent accidental deletion"""
        return False
