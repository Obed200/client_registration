"""
Middleware for audit logging and security
"""
import logging
from django.utils.deprecation import MiddlewareMixin
from clients.models import AuditLog

audit_logger = logging.getLogger('audit')


class AuditLogMiddleware(MiddlewareMixin):
    """Log all admin actions and important user activities"""
    
    def get_client_ip(self, request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    def process_request(self, request):
        # Store IP and user agent for logging
        request.client_ip = self.get_client_ip(request)
        request.user_agent = request.META.get('HTTP_USER_AGENT', '')
        return None
    
    def process_response(self, request, response):
        # Log important actions
        path = request.path
        
        # Log login attempts
        if path == '/login/' and request.method == 'POST':
            action = 'login'
            if response.status_code == 302:  # Successful redirect after login
                AuditLog.objects.create(
                    user=request.user if request.user.is_authenticated else None,
                    action=action,
                    ip_address=getattr(request, 'client_ip', ''),
                    user_agent=getattr(request, 'user_agent', '')
                )
        
        # Log logout
        elif path == '/logout/' and request.method == 'POST':
            if request.user.is_authenticated:
                AuditLog.objects.create(
                    user=request.user,
                    action='logout',
                    ip_address=getattr(request, 'client_ip', ''),
                    user_agent=getattr(request, 'user_agent', '')
                )
        
        # Log admin access
        elif path.startswith('/admin/') and request.user.is_staff:
            AuditLog.objects.create(
                user=request.user,
                action='admin_access',
                description=f"Accessed {path}",
                ip_address=getattr(request, 'client_ip', ''),
                user_agent=getattr(request, 'user_agent', '')
            )
        
        return response


class SecurityHeadersMiddleware(MiddlewareMixin):
    """Add security headers to all responses"""
    
    def process_response(self, request, response):
        # Prevent clickjacking
        response['X-Frame-Options'] = 'DENY'
        
        # Prevent MIME sniffing
        response['X-Content-Type-Options'] = 'nosniff'
        
        # Enable XSS filter
        response['X-XSS-Protection'] = '1; mode=block'
        
        # Referrer policy
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        # Feature policy
        response['Permissions-Policy'] = 'accelerometer=(), camera=(), geolocation=(), gyroscope=(), magnetometer=(), microphone=(), payment=(), usb=()'
        
        return response
