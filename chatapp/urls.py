from django.urls import path
from .views import StartChatView, ChatThreadListView, ChatThreadDetailView, SendMessageView, GetMessagesView

urlpatterns = [
    path('start/<int:item_id>/', StartChatView.as_view(), name='start-chat'),
    path('threads/', ChatThreadListView.as_view(), name='chat-list'),
    path('thread/<int:pk>/', ChatThreadDetailView.as_view(), name='chat-detail'),
    path('thread/<int:thread_id>/send/', SendMessageView.as_view(), name='send-message'),
    path('thread/<int:thread_id>/messages/', GetMessagesView.as_view(), name='get-messages'),
]
