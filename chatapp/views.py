from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, DetailView, View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from .models import ChatThread, ChatMessage
from auctions.models import AuctionItem

class StartChatView(LoginRequiredMixin, View):
    """
    Creates a chat thread when a buyer clicks 'Chat with Seller'
    Redirects to thread detail
    """
    def get(self, request, item_id):
        item = get_object_or_404(AuctionItem, id=item_id)
        
        # Prevent seller from chatting with themselves
        if item.seller == request.user:
            messages.error(request, "You cannot chat with yourself about your own item.")
            return redirect('auction-detail', pk=item_id)
        
        # Get or create chat thread
        thread, created = ChatThread.objects.get_or_create(
            buyer=request.user,
            seller=item.seller,
            item=item
        )
        
        if created:
            messages.success(request, f"Chat started with {item.seller.username} about {item.title}")
        
        return redirect('chat-detail', pk=thread.id)


class ChatThreadListView(LoginRequiredMixin, ListView):
    """
    Shows all chat threads of logged-in user (buyer or seller)
    """
    model = ChatThread
    template_name = 'chatapp/chat_list.html'
    context_object_name = 'threads'
    paginate_by = 20

    def get_queryset(self):
        # Get threads where user is either buyer or seller
        return ChatThread.objects.filter(
            Q(buyer=self.request.user) | Q(seller=self.request.user)
        ).select_related('buyer', 'seller', 'item').prefetch_related('messages').order_by('-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Add role information for each thread
        threads_with_roles = []
        for thread in context['threads']:
            thread.user_role = 'Buyer' if thread.buyer == self.request.user else 'Seller'
            thread.other_user = thread.seller if thread.buyer == self.request.user else thread.buyer
            thread.last_message = thread.get_last_message()
            threads_with_roles.append(thread)
        context['threads'] = threads_with_roles
        return context


class ChatThreadDetailView(LoginRequiredMixin, DetailView):
    """
    Displays all messages in a specific chat thread
    Includes a form at the bottom to send a message
    """
    model = ChatThread
    template_name = 'chatapp/chat_detail.html'
    context_object_name = 'thread'

    def get_queryset(self):
        # Only allow access if user is part of the thread
        return ChatThread.objects.filter(
            Q(buyer=self.request.user) | Q(seller=self.request.user)
        )
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        thread = self.get_object()
        
        # Get all messages in reverse order (oldest first for display)
        context['messages'] = thread.messages.order_by('timestamp')
        
        # Determine user role (use self.request.user instead of request.user)
        context['user_role'] = 'Buyer' if thread.buyer == self.request.user else 'Seller'
        context['other_user'] = thread.seller if thread.buyer == self.request.user else thread.buyer
        
        return context


class SendMessageView(LoginRequiredMixin, View):
    """
    Handles sending a message (POST request)
    Saves ChatMessage and redirects back to thread detail
    """
    def post(self, request, thread_id):
        # Get thread where user is either buyer or seller
        try:
            thread = ChatThread.objects.get(
                Q(buyer=request.user) | Q(seller=request.user),
                id=thread_id
            )
        except ChatThread.DoesNotExist:
            messages.error(request, "Thread not found or you don't have permission.")
            return redirect('chat-list')
        
        message_text = request.POST.get('message', '').strip()
        
        if message_text:
            chat_message = ChatMessage.objects.create(
                thread=thread,
                sender=request.user,
                message=message_text
            )
            
            # If AJAX request, return JSON (no success message)
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': True,
                    'id': chat_message.id,
                    'message': chat_message.message,
                    'sender': chat_message.sender.username,
                    'timestamp': chat_message.timestamp.strftime('%I:%M %p'),
                    'is_current_user': chat_message.sender == request.user
                })
            
            # Only show success message for non-AJAX requests
            messages.success(request, "Message sent!")
        else:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'error': 'Message cannot be empty'})
            messages.error(request, "Message cannot be empty.")
        
        return redirect('chat-detail', pk=thread_id)


class GetMessagesView(LoginRequiredMixin, View):
    """
    AJAX endpoint to fetch new messages
    """
    def get(self, request, thread_id):
        try:
            thread = ChatThread.objects.get(
                Q(buyer=request.user) | Q(seller=request.user),
                id=thread_id
            )
        except ChatThread.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Thread not found'})
        
        last_message_id = request.GET.get('last_message_id', 0)
        
        # Get messages after the last received message
        new_messages = thread.messages.filter(
            id__gt=last_message_id
        ).order_by('timestamp')[:50]
        
        messages_data = [{
            'id': msg.id,
            'message': msg.message,
            'sender': msg.sender.username,
            'timestamp': msg.timestamp.strftime('%I:%M %p'),
            'is_current_user': msg.sender == request.user
        } for msg in new_messages]
        
        return JsonResponse({
            'success': True,
            'messages': messages_data
        })
