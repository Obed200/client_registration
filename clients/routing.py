"""
URL routing for Django Channels WebSocket consumers
"""
from django.urls import re_path
from clients.consumers import ClientUpdateConsumer, NotificationConsumer

websocket_urlpatterns = [
    re_path(r'ws/client-updates/$', ClientUpdateConsumer.as_asgi()),
    re_path(r'ws/notifications/$', NotificationConsumer.as_asgi()),
]
