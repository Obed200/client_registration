from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('form/', views.receptionist_form, name='receptionist_form'),
    path('display/', views.display_dashboard, name='display_dashboard'),
    path('api/latest-client/', views.get_latest_client, name='get_latest_client'),
    path('api/clients/', views.get_clients_json, name='get_clients_json'),
    path('list/', views.clients_list, name='clients_list'),
]
