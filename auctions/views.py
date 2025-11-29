from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views import View
from django.views.generic import CreateView, UpdateView, DeleteView, ListView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.contrib import messages
from django.utils import timezone
from decimal import Decimal, InvalidOperation
from django.db.models import Q, Count
from datetime import timedelta
from .models import AuctionItem, Bid, Category, Watchlist, AuctionImage
from .forms import AuctionItemForm, BidForm, AuctionSearchForm
from .utils import close_expired_auctions


class HomeView(ListView):
    model = AuctionItem
    template_name = 'auctions/home.html'
    context_object_name = 'auctions'
    paginate_by = 12

    def get_queryset(self):
        close_expired_auctions()
        queryset = AuctionItem.objects.filter(
            is_active=True,
            approval_status='approved',
            end_time__gt=timezone.now()
        ).select_related('seller', 'category')
        
        query = self.request.GET.get('query', '').strip()
        category_id = self.request.GET.get('category', '')
        seller = self.request.GET.get('seller', '').strip()
        min_price = self.request.GET.get('min_price', '')
        max_price = self.request.GET.get('max_price', '')
        sort_by = self.request.GET.get('sort_by', '-created_at')
        status = self.request.GET.get('status', '')
        
        if query:
            queryset = queryset.filter(Q(title__icontains=query) | Q(description__icontains=query))
        if category_id:
            queryset = queryset.filter(category_id=category_id)
        if seller:
            queryset = queryset.filter(seller__username__icontains=seller)
        if min_price:
            try:
                queryset = queryset.filter(current_price__gte=Decimal(min_price))
            except (ValueError, InvalidOperation):
                pass
        if max_price:
            try:
                queryset = queryset.filter(current_price__lte=Decimal(max_price))
            except (ValueError, InvalidOperation):
                pass
        if status == 'ending_soon':
            ending_soon_time = timezone.now() + timedelta(hours=24)
            queryset = queryset.filter(end_time__lte=ending_soon_time)
        queryset = queryset.order_by(sort_by) if sort_by else queryset.order_by('-created_at')
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_form'] = AuctionSearchForm(self.request.GET or None)
        context['total_results'] = self.get_queryset().count()
        context['has_filters'] = any([
            self.request.GET.get('query'), self.request.GET.get('category'),
            self.request.GET.get('seller'), self.request.GET.get('min_price'),
            self.request.GET.get('max_price')
        ])
        return context


class AuctionDetailView(DetailView):
    model = AuctionItem
    template_name = 'auctions/auction_detail.html'
    context_object_name = 'auction'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['bid_form'] = BidForm()
        context['bids'] = self.object.bids.select_related('bidder')[:10]
        context['highest_bid'] = self.object.bids.first()
        return context


class PlaceBidView(LoginRequiredMixin, View):
    def post(self, request, pk):
        auction = get_object_or_404(AuctionItem, pk=pk)
        form = BidForm(request.POST)

        if not auction.is_active:
            messages.error(request, 'This auction is no longer active.')
            return redirect('auction-detail', pk=pk)
        if auction.end_time <= timezone.now():
            auction.is_active = False
            auction.save()
            messages.error(request, 'This auction has ended.')
            return redirect('auction-detail', pk=pk)
        if auction.seller == request.user:
            messages.error(request, 'You cannot bid on your own auction.')
            return redirect('auction-detail', pk=pk)
        if form.is_valid():
            bid_amount = form.cleaned_data['amount']
            if bid_amount <= auction.current_price:
                messages.error(request, f'Bid must be greater than current price ${auction.current_price}')
                return redirect('auction-detail', pk=pk)
            Bid.objects.create(item=auction, bidder=request.user, amount=bid_amount)
            auction.current_price = bid_amount
            auction.save()
            messages.success(request, f'Bid placed successfully for ${bid_amount}!')
            return redirect('auction-detail', pk=pk)
        messages.error(request, 'Invalid bid amount.')
        return redirect('auction-detail', pk=pk)


class CreateAuctionView(LoginRequiredMixin, CreateView):
    model = AuctionItem
    form_class = AuctionItemForm
    template_name = 'auctions/create_auction.html'
    success_url = reverse_lazy('my-auctions')

    def form_valid(self, form):
        form.instance.seller = self.request.user
        form.instance.approval_status = 'pending'
        self.object = form.save()
        for idx, image_file in enumerate(self.request.FILES.getlist('images')):
            AuctionImage.objects.create(auction=self.object, image=image_file, order=idx)
        messages.success(self.request, 'Auction created! It will be visible after admin approval.')
        return redirect(self.success_url)


class EditAuctionView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = AuctionItem
    form_class = AuctionItemForm
    template_name = 'auctions/edit_auction.html'
    success_url = reverse_lazy('my-auctions')

    def test_func(self):
        return self.get_object().seller == self.request.user
    
    def form_valid(self, form):
        self.object = form.save()
        images = self.request.FILES.getlist('images')
        if images:
            max_order = self.object.images.count()
            for idx, image_file in enumerate(images):
                AuctionImage.objects.create(auction=self.object, image=image_file, order=max_order + idx)
        messages.success(self.request, 'Auction updated successfully!')
        return redirect(self.success_url)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['existing_images'] = self.object.images.all()
        return context


class DeleteAuctionImageView(LoginRequiredMixin, View):
    def post(self, request, pk):
        image = get_object_or_404(AuctionImage, pk=pk)
        auction = image.auction
        if auction.seller != request.user:
            messages.error(request, 'You do not have permission to delete this image.')
            return redirect('edit-auction', pk=auction.pk)
        image.delete()
        messages.success(request, 'Image deleted successfully!')
        return redirect('edit-auction', pk=auction.pk)


class DeleteAuctionView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = AuctionItem
    template_name = 'auctions/delete_auction.html'
    success_url = reverse_lazy('my-auctions')

    def test_func(self):
        return self.get_object().seller == self.request.user


class MyAuctionsView(LoginRequiredMixin, ListView):
    model = AuctionItem
    template_name = 'auctions/my_auctions.html'
    context_object_name = 'auctions'
    paginate_by = 10

    def get_queryset(self):
        return AuctionItem.objects.filter(seller=self.request.user).order_by('-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user_auctions = AuctionItem.objects.filter(seller=self.request.user)
        context['pending_count'] = user_auctions.filter(approval_status='pending').count()
        context['rejected_count'] = user_auctions.filter(approval_status='rejected').count()
        context['approved_count'] = user_auctions.filter(approval_status='approved').count()
        return context


class PendingAuctionsView(LoginRequiredMixin, ListView):
    model = AuctionItem
    template_name = 'auctions/pending_auctions.html'
    context_object_name = 'auctions'
    paginate_by = 10

    def get_queryset(self):
        return AuctionItem.objects.filter(seller=self.request.user, approval_status='pending').order_by('-created_at')


class RejectedAuctionsView(LoginRequiredMixin, ListView):
    model = AuctionItem
    template_name = 'auctions/rejected_auctions.html'
    context_object_name = 'auctions'
    paginate_by = 10

    def get_queryset(self):
        return AuctionItem.objects.filter(seller=self.request.user, approval_status='rejected').order_by('-created_at')


class AdvancedSearchView(ListView):
    model = AuctionItem
    template_name = 'auctions/advanced_search.html'
    context_object_name = 'auctions'
    paginate_by = 20

    def get_queryset(self):
        close_expired_auctions()
        queryset = AuctionItem.objects.filter(
            is_active=True, approval_status='approved', end_time__gt=timezone.now()
        ).select_related('seller', 'category').annotate(bid_count=Count('bids'))
        
        form = AuctionSearchForm(self.request.GET)
        if form.is_valid():
            if form.cleaned_data.get('query'):
                queryset = queryset.filter(Q(title__icontains=form.cleaned_data['query']) | Q(description__icontains=form.cleaned_data['query']))
            if form.cleaned_data.get('category'):
                queryset = queryset.filter(category=form.cleaned_data['category'])
            if form.cleaned_data.get('seller'):
                queryset = queryset.filter(seller__username__icontains=form.cleaned_data['seller'])
            if form.cleaned_data.get('min_price'):
                queryset = queryset.filter(current_price__gte=form.cleaned_data['min_price'])
            if form.cleaned_data.get('max_price'):
                queryset = queryset.filter(current_price__lte=form.cleaned_data['max_price'])
            if form.cleaned_data.get('status') == 'ending_soon':
                queryset = queryset.filter(end_time__lte=timezone.now() + timedelta(hours=24))
            queryset = queryset.order_by(form.cleaned_data.get('sort_by') or '-created_at')
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search_form'] = AuctionSearchForm(self.request.GET or None)
        context['total_results'] = self.get_queryset().count()
        context['categories'] = Category.objects.all()
        return context


class WatchlistView(LoginRequiredMixin, ListView):
    model = Watchlist
    template_name = 'auctions/watchlist.html'
    context_object_name = 'watchlist_items'
    paginate_by = 12

    def get_queryset(self):
        return Watchlist.objects.filter(user=self.request.user).select_related('item', 'item__seller', 'item__category')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_watching'] = self.get_queryset().count()
        return context


class AddToWatchlistView(LoginRequiredMixin, View):
    def post(self, request, pk):
        auction = get_object_or_404(AuctionItem, pk=pk)
        _, created = Watchlist.objects.get_or_create(user=request.user, item=auction)
        if created:
            messages.success(request, f'"{auction.title}" added to your watchlist!')
        else:
            messages.info(request, 'This item is already in your watchlist.')
        next_url = request.POST.get('next', request.META.get('HTTP_REFERER', 'auction-detail'))
        return redirect('auction-detail', pk=pk) if next_url == 'auction-detail' else redirect(next_url)


class RemoveFromWatchlistView(LoginRequiredMixin, View):
    def post(self, request, pk):
        auction = get_object_or_404(AuctionItem, pk=pk)
        deleted_count, _ = Watchlist.objects.filter(user=request.user, item=auction).delete()
        if deleted_count > 0:
            messages.success(request, f'"{auction.title}" removed from your watchlist.')
        else:
            messages.warning(request, 'This item was not in your watchlist.')
        next_url = request.POST.get('next', request.META.get('HTTP_REFERER', 'watchlist'))
        return redirect('watchlist') if 'watchlist' in next_url else redirect('auction-detail', pk=pk)
