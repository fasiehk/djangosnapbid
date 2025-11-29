from django.utils import timezone
from .models import AuctionItem

def close_expired_auctions():
    """
    Finds auctions where end_time < now and is_active=True
    Marks them as inactive
    Returns the count of closed auctions
    """
    expired_auctions = AuctionItem.objects.filter(
        end_time__lt=timezone.now(),
        is_active=True
    )
    
    count = expired_auctions.count()
    expired_auctions.update(is_active=False)
    
    return count
