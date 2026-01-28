"""
Django Channels consumers for real-time WebSocket updates
Handles live client display updates without page refresh
"""
import json
import logging
from channels.generic.websocket import AsyncWebsocketConsumer, WebsocketConsumer
from channels.db import database_sync_to_async
from django.utils import timezone
from clients.models import Client

logger = logging.getLogger('clients')


class ClientUpdateConsumer(AsyncWebsocketConsumer):
    """
    WebSocket consumer for real-time client display updates.
    When a new client is registered, all connected TV displays update instantly.
    """
    
    async def connect(self):
        """Handle new WebSocket connection"""
        self.room_name = 'client_updates'
        self.room_group_name = f'group_{self.room_name}'
        
        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        # Send latest client on connection
        latest_client = await self.get_latest_client()
        if latest_client:
            await self.send(text_data=json.dumps({
                'type': 'client_update',
                'data': latest_client
            }))
        
        logger.info(f"WebSocket connected: {self.channel_name}")
    
    async def disconnect(self, close_code):
        """Handle WebSocket disconnect"""
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
        
        logger.info(f"WebSocket disconnected: {self.channel_name}")
    
    async def receive(self, text_data):
        """Receive message from WebSocket"""
        try:
            data = json.loads(text_data)
            message_type = data.get('type')
            
            if message_type == 'ping':
                # Respond to ping with pong for connection health check
                await self.send(text_data=json.dumps({
                    'type': 'pong',
                    'timestamp': timezone.now().isoformat()
                }))
            
            elif message_type == 'get_latest':
                # Client requested latest data
                latest_client = await self.get_latest_client()
                await self.send(text_data=json.dumps({
                    'type': 'client_update',
                    'data': latest_client
                }))
        
        except json.JSONDecodeError:
            logger.error(f"Invalid JSON received: {text_data}")
        except Exception as e:
            logger.error(f"Error in receive: {str(e)}")
    
    async def client_update(self, event):
        """Handle client update message from group"""
        # Send client update to WebSocket
        await self.send(text_data=json.dumps({
            'type': 'client_update',
            'data': event['data']
        }))
    
    @database_sync_to_async
    def get_latest_client(self):
        """Get the latest client from database"""
        try:
            client = Client.objects.filter(is_deleted=False).first()
            if client:
                return {
                    'id': client.id,
                    'names': client.names,
                    'phone': client.phone,
                    'product': client.product,
                    'address': client.address,
                    'time': client.formatted_time,
                    'company': client.company,
                    'welcome_message': client.welcome_message,
                    'created_at': client.created_at.isoformat(),
                }
            return None
        except Exception as e:
            logger.error(f"Error getting latest client: {str(e)}")
            return None


class NotificationConsumer(AsyncWebsocketConsumer):
    """
    General notification consumer for system alerts and notifications
    """
    
    async def connect(self):
        """Handle connection"""
        self.room_name = 'notifications'
        self.room_group_name = f'group_{self.room_name}'
        
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
        logger.info(f"Notification consumer connected: {self.channel_name}")
    
    async def disconnect(self, close_code):
        """Handle disconnect"""
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def notification_message(self, event):
        """Handle notification message"""
        await self.send(text_data=json.dumps({
            'type': 'notification',
            'message': event['message'],
            'level': event.get('level', 'info'),
            'timestamp': timezone.now().isoformat()
        }))


# Synchronous consumer for fallback (in case async has issues)
class ClientUpdateSyncConsumer(WebsocketConsumer):
    """
    Synchronous WebSocket consumer as fallback option.
    Use AsyncWebsocketConsumer (ClientUpdateConsumer) for production.
    """
    
    def connect(self):
        """Handle connection"""
        self.room_name = 'client_updates'
        self.room_group_name = f'group_{self.room_name}'
        
        self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        self.accept()
        
        # Send latest client on connection
        latest_client = self.get_latest_client()
        if latest_client:
            self.send(text_data=json.dumps({
                'type': 'client_update',
                'data': latest_client
            }))
    
    def disconnect(self, close_code):
        """Handle disconnect"""
        self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    def receive(self, text_data):
        """Receive from WebSocket"""
        try:
            data = json.loads(text_data)
            message_type = data.get('type')
            
            if message_type == 'ping':
                self.send(text_data=json.dumps({
                    'type': 'pong',
                    'timestamp': timezone.now().isoformat()
                }))
            
            elif message_type == 'get_latest':
                latest_client = self.get_latest_client()
                self.send(text_data=json.dumps({
                    'type': 'client_update',
                    'data': latest_client
                }))
        
        except json.JSONDecodeError:
            logger.error(f"Invalid JSON: {text_data}")
    
    def client_update(self, event):
        """Handle client update"""
        self.send(text_data=json.dumps({
            'type': 'client_update',
            'data': event['data']
        }))
    
    def get_latest_client(self):
        """Get latest client"""
        try:
            client = Client.objects.filter(is_deleted=False).first()
            if client:
                return {
                    'id': client.id,
                    'names': client.names,
                    'phone': client.phone,
                    'product': client.product,
                    'address': client.address,
                    'time': client.formatted_time,
                    'company': client.company,
                    'welcome_message': client.welcome_message,
                    'created_at': client.created_at.isoformat(),
                }
            return None
        except Exception as e:
            logger.error(f"Error: {str(e)}")
            return None
