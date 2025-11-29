from django.urls import path
from .views import (
    HomeView, CreateAuctionView, EditAuctionView, 
    DeleteAuctionView, MyAuctionsView, AuctionDetailView, PlaceBidView,
    AdvancedSearchView, WatchlistView, AddToWatchlistView, RemoveFromWatchlistView,
    DeleteAuctionImageView, PendingAuctionsView, RejectedAuctionsView
)

urlpatterns = [
    path('', HomeView.as_view(), name='auctions-home'),
    path('search/', AdvancedSearchView.as_view(), name='advanced-search'),
    path('auction/<int:pk>/', AuctionDetailView.as_view(), name='auction-detail'),
    path('auction/<int:pk>/bid/', PlaceBidView.as_view(), name='place-bid'),
    path('my-auctions/', MyAuctionsView.as_view(), name='my-auctions'),
    path('create/', CreateAuctionView.as_view(), name='create-auction'),
    path('edit/<int:pk>/', EditAuctionView.as_view(), name='edit-auction'),
    path('delete/<int:pk>/', DeleteAuctionView.as_view(), name='delete-auction'),
    path('image/delete/<int:pk>/', DeleteAuctionImageView.as_view(), name='delete-auction-image'),
    path('watchlist/', WatchlistView.as_view(), name='watchlist'),
    path('watchlist/add/<int:pk>/', AddToWatchlistView.as_view(), name='add-to-watchlist'),
    path('watchlist/remove/<int:pk>/', RemoveFromWatchlistView.as_view(), name='remove-from-watchlist'),
    path('pending/', PendingAuctionsView.as_view(), name='pending-auctions'),
    path('rejected/', RejectedAuctionsView.as_view(), name='rejected-auctions'),
]
