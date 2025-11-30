from .models import Watchlist

def watchlist_context(request):
    """Add watchlist data to all templates"""
    if request.user.is_authenticated:
        watchlist_count = Watchlist.objects.filter(user=request.user).count()
        user_watchlist_ids = list(Watchlist.objects.filter(user=request.user).values_list('item_id', flat=True))
    else:
        watchlist_count = 0
        user_watchlist_ids = []
    
    return {
        'watchlist_count': watchlist_count,
        'user_watchlist_ids': user_watchlist_ids,
    }
