def watchlist_context(request):
    """Add watchlist item IDs to context for all templates"""
    if request.user.is_authenticated:
        watchlist_ids = list(request.user.watchlist_items.values_list('item_id', flat=True))
        watchlist_count = len(watchlist_ids)
    else:
        watchlist_ids = []
        watchlist_count = 0
    
    return {
        'user_watchlist_ids': watchlist_ids,
        'watchlist_count': watchlist_count,
    }
