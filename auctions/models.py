from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        verbose_name_plural = 'Categories'

    def __str__(self):
        return self.name


class AuctionItem(models.Model):
    APPROVAL_STATUS_CHOICES = [
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='auction_items')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    starting_price = models.DecimalField(max_digits=10, decimal_places=2)
    current_price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='auctions/images/', blank=True, null=True)  # Keep for backward compatibility
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='items')
    created_at = models.DateTimeField(auto_now_add=True)
    end_time = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    
    # Approval fields
    approval_status = models.CharField(
        max_length=20, 
        choices=APPROVAL_STATUS_CHOICES, 
        default='pending'
    )
    approved_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='approved_auctions'
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True)

    def __str__(self):
        return self.title

    def get_highest_bid(self):
        """Returns the highest bid object or None"""
        return self.bids.first()  # Already ordered by -timestamp, which correlates with highest amount
    
    def get_bid_count(self):
        """Returns the total number of bids"""
        return self.bids.count()
    
    def is_expired(self):
        """Check if auction has ended"""
        return timezone.now() > self.end_time
    
    def get_primary_image(self):
        """Returns the primary image or first image from gallery"""
        if self.image:
            return self.image
        first_image = self.images.first()
        return first_image.image if first_image else None
    
    def is_publicly_visible(self):
        """Check if auction should be visible to public"""
        return self.approval_status == 'approved' and self.is_active


class Bid(models.Model):
    item = models.ForeignKey(AuctionItem, on_delete=models.CASCADE, related_name='bids')
    bidder = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bids')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-amount', '-timestamp']  # Order by highest amount first, then most recent

    def __str__(self):
        return f"{self.bidder.username} - ${self.amount} on {self.item.title}"
    
    def get_status(self):
        """
        Returns bid status: Leading, Outbid, Won, or Lost
        """
        auction = self.item
        highest_bid = auction.get_highest_bid()
        
        # Check if auction has ended
        if auction.is_expired() or not auction.is_active:
            if highest_bid and highest_bid.id == self.id:
                return 'Won'
            else:
                return 'Lost'
        else:
            # Auction is still active
            if highest_bid and highest_bid.id == self.id:
                return 'Leading'
            else:
                return 'Outbid'
    
    def get_status_class(self):
        """Returns Bootstrap class for status badge"""
        status = self.get_status()
        status_classes = {
            'Leading': 'success',
            'Outbid': 'warning',
            'Won': 'primary',
            'Lost': 'danger'
        }
        return status_classes.get(status, 'secondary')


class Watchlist(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='watchlist_items')
    item = models.ForeignKey(AuctionItem, on_delete=models.CASCADE, related_name='watchers')
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'item']
        ordering = ['-added_at']

    def __str__(self):
        return f"{self.user.username} watching {self.item.title}"


class AuctionImage(models.Model):
    auction = models.ForeignKey(AuctionItem, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='auctions/gallery/')
    caption = models.CharField(max_length=200, blank=True)
    order = models.PositiveIntegerField(default=0)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', 'uploaded_at']

    def __str__(self):
        return f"Image for {self.auction.title}"
