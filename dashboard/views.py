from django.shortcuts import render
from django.views.generic import ListView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count, Max
from auctions.models import Bid, AuctionItem

class BuyerDashboardView(LoginRequiredMixin, ListView):
    model = Bid
    template_name = 'dashboard/buyer_dashboard.html'
    context_object_name = 'bids'
    paginate_by = 20

    def get_queryset(self):
        return Bid.objects.filter(
            bidder=self.request.user
        ).select_related('item', 'item__seller', 'item__category').order_by('-timestamp')


class SellerDashboardView(LoginRequiredMixin, ListView):
    model = AuctionItem
    template_name = 'dashboard/seller_dashboard.html'
    context_object_name = 'auctions'
    paginate_by = 20

    def get_queryset(self):
        return AuctionItem.objects.filter(
            seller=self.request.user
        ).prefetch_related('bids').annotate(
            bid_count=Count('bids'),
            highest_bid_amount=Max('bids__amount')
        ).order_by('-created_at')
