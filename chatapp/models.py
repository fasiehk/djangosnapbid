from django.db import models
from django.contrib.auth.models import User
from auctions.models import AuctionItem

class ChatThread(models.Model):
    buyer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='buyer_threads')
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='seller_threads')
    item = models.ForeignKey(AuctionItem, on_delete=models.CASCADE, related_name='chat_threads')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Ensure a buyer cannot have two threads with same seller and item
        unique_together = [['buyer', 'seller', 'item']]
        ordering = ['-created_at']

    def __str__(self):
        return f"Chat: {self.buyer.username} & {self.seller.username} about {self.item.title}"

    def get_last_message(self):
        """Returns the most recent message in this thread"""
        return self.messages.first()


class ChatMessage(models.Model):
    thread = models.ForeignKey(ChatThread, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.sender.username}: {self.message[:50]}"
