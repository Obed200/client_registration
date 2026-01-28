"""
Context processors for template rendering
"""
from django.conf import settings
from clients.models import BrandingSettings


def branding_context(request):
    """Inject branding settings into all templates"""
    try:
        branding = BrandingSettings.objects.first()
        if not branding:
            branding = BrandingSettings.objects.create()
    except:
        branding = None
    
    return {
        'site_name': settings.SITE_NAME,
        'site_color': settings.SITE_COLOR,
        'site_secondary_color': settings.SITE_SECONDARY_COLOR,
        'branding': branding,
        'enable_kiosk_mode': settings.ENABLE_KIOSK_MODE,
    }


def user_role_context(request):
    """Inject user role information into templates"""
    user_role = None
    if request.user.is_authenticated:
        try:
            user_role = request.user.profile.role
        except:
            user_role = 'receptionist'
    
    return {
        'user_role': user_role,
    }
