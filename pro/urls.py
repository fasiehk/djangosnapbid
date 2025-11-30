"""
URL configuration for pro project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

# Chat views wired directly to ensure names match templates/JS
from chatapp.views import (
    ChatThreadListView, ChatThreadDetailView, StartChatView,
    SendMessageView, GetMessagesView
)

urlpatterns = [
    path('admin/', admin.site.urls),

    # Apps
    path('', include('auctions.urls')),
    path('accounts/', include('accounts.urls')),
    path('dashboard/', include('dashboard.urls')),

    # Chat routes (names used in templates/JS)
    path('chat/threads/', ChatThreadListView.as_view(), name='chat-list'),
    path('chat/thread/<int:pk>/', ChatThreadDetailView.as_view(), name='chat-detail'),
    path('chat/start/<int:item_id>/', StartChatView.as_view(), name='start-chat'),
    path('chat/thread/<int:thread_id>/send/', SendMessageView.as_view(), name='send-message'),
    path('chat/thread/<int:thread_id>/messages/', GetMessagesView.as_view(), name='get-messages'),
]

# Static/media in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
