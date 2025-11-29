from django.contrib import admin
from .models import ChatThread, ChatMessage

@admin.register(ChatThread)
class ChatThreadAdmin(admin.ModelAdmin):
    list_display = ['buyer', 'seller', 'item', 'created_at']
    list_filter = ['created_at']
    search_fields = ['buyer__username', 'seller__username', 'item__title']
    date_hierarchy = 'created_at'

@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ['sender', 'thread', 'message_preview', 'timestamp']
    list_filter = ['timestamp']
    search_fields = ['sender__username', 'message']
    date_hierarchy = 'timestamp'
    
    def message_preview(self, obj):
        return obj.message[:50] + '...' if len(obj.message) > 50 else obj.message
    message_preview.short_description = 'Message'
