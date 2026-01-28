from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.core import serializers
import json
from .models import Client
from .forms import ClientForm


def index(request):
    """Redirect to receptionist form"""
    return redirect('receptionist_form')


def receptionist_form(request):
    """
    Receptionist form view - allows data entry of new clients
    """
    if request.method == 'POST':
        form = ClientForm(request.POST)
        if form.is_valid():
            client = form.save()
            return render(request, 'clients/form_success.html', {
                'client': client,
                'success': True
            })
    else:
        form = ClientForm()
    
    # Get recent clients for reference
    recent_clients = Client.objects.all()[:5]
    
    return render(request, 'clients/receptionist_form.html', {
        'form': form,
        'recent_clients': recent_clients
    })


def display_dashboard(request):
    """
    Smart TV Display - shows welcome message and client information
    Automatically updates every 3 seconds via JavaScript
    """
    current_client = Client.objects.first()  # Get most recent client
    
    return render(request, 'clients/display_dashboard.html', {
        'current_client': current_client
    })


@require_http_methods(["GET"])
def get_latest_client(request):
    """
    API endpoint for AJAX requests - returns latest client data as JSON
    Used for live updates on the display dashboard
    """
    try:
        client = Client.objects.first()
        if client:
            data = {
                'id': client.id,
                'names': client.names,
                'phone': client.phone,
                'product': client.product,
                'address': client.address,
                'time': client.formatted_time,
                'message': client.message,
                'company': client.get_company_display(),
                'welcome_message': client.welcome_message,
                'exists': True
            }
        else:
            data = {'exists': False}
        return JsonResponse(data)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@require_http_methods(["GET"])
def get_clients_json(request):
    """
    API endpoint - returns list of recent clients as JSON
    Useful for dashboard analytics or future mobile app integration
    """
    limit = request.GET.get('limit', 10)
    try:
        limit = int(limit)
    except:
        limit = 10
    
    clients = Client.objects.all()[:limit]
    clients_data = []
    
    for client in clients:
        clients_data.append({
            'id': client.id,
            'names': client.names,
            'phone': client.phone,
            'product': client.product,
            'address': client.address,
            'time': client.time.isoformat(),
            'formatted_time': client.formatted_time,
            'company': client.get_company_display(),
        })
    
    return JsonResponse({'clients': clients_data})


def clients_list(request):
    """
    Administrative view - lists all recorded clients
    Useful for receptionist to verify entries
    """
    clients = Client.objects.all()
    return render(request, 'clients/clients_list.html', {
        'clients': clients,
        'total_count': clients.count()
    })
