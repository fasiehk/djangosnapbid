from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum, Avg, Q
from auctions.models import AuctionItem, Bid
from django.utils import timezone

@login_required
def buyer_dashboard(request):
    # Get all bids by the user
    user_bids = Bid.objects.filter(bidder=request.user).select_related('item').order_by('-timestamp')
    
    # Calculate statistics
    leading_bids = []
    outbid_bids = []
    won_bids = []
    lost_bids = []
    
    for bid in user_bids:
        auction = bid.item
        highest_bid = auction.get_highest_bid()
        
        if auction.is_active and highest_bid and highest_bid.bidder == request.user:
            leading_bids.append(bid)
        elif auction.is_active and (not highest_bid or highest_bid.bidder != request.user):
            outbid_bids.append(bid)
        elif not auction.is_active and highest_bid and highest_bid.bidder == request.user:
            won_bids.append(bid)
        elif not auction.is_active:
            lost_bids.append(bid)
    
    # Get unique bids (latest bid per auction)
    seen_auctions = set()
    unique_bids = []
    for bid in user_bids:
        if bid.item.id not in seen_auctions:
            seen_auctions.add(bid.item.id)
            bid.status = bid.get_status()
            unique_bids.append(bid)
    
    context = {
        'bids': unique_bids,
        'total_bids': user_bids.count(),
        'leading_count': len(leading_bids),
        'outbid_count': len(outbid_bids),
        'won_count': len(won_bids),
        'lost_count': len(lost_bids),
    }
    
    return render(request, 'dashboard/buyer_dashboard.html', context)


@login_required
def seller_dashboard(request):
    # Get all auctions by the seller
    all_auctions = AuctionItem.objects.filter(seller=request.user).prefetch_related('bids')
    
    # Calculate statistics
    total_auctions = all_auctions.count()
    active_auctions = all_auctions.filter(is_active=True, end_time__gt=timezone.now()).count()
    pending_count = all_auctions.filter(approval_status='pending').count()
    
    # Calculate total bids received
    total_bids = Bid.objects.filter(item__seller=request.user).count()
    
    # Calculate total revenue (sum of current prices of all auctions with bids)
    total_revenue = all_auctions.filter(bids__isnull=False).aggregate(
        total=Sum('current_price')
    )['total'] or 0
    
    # Get recent auctions with activity (auctions that have bids)
    recent_auctions = all_auctions.filter(
        bids__isnull=False
    ).distinct().order_by('-created_at')[:10]
    
    # Calculate analytics
    auctions_with_bids = all_auctions.filter(bids__isnull=False).distinct()
    average_bid = Bid.objects.filter(
        item__seller=request.user
    ).aggregate(avg=Avg('amount'))['avg'] or 0
    
    # Success rate (auctions with bids / total auctions)
    success_rate = (auctions_with_bids.count() / total_auctions * 100) if total_auctions > 0 else 0
    
    # Average bids per auction
    avg_bids_per_auction = (total_bids / total_auctions) if total_auctions > 0 else 0
    
    context = {
        'total_auctions': total_auctions,
        'active_auctions': active_auctions,
        'pending_count': pending_count,
        'total_bids': total_bids,
        'total_revenue': total_revenue,
        'recent_auctions': recent_auctions,
        'average_bid': average_bid,
        'success_rate': success_rate,
        'avg_bids_per_auction': avg_bids_per_auction,
    }
    
    return render(request, 'dashboard/seller_dashboard.html', context)
