from django.contrib import admin
from django.utils import timezone
from django.contrib import messages as admin_messages
from .models import Category, AuctionItem, Bid, Watchlist, AuctionImage

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']

class AuctionImageInline(admin.TabularInline):
    model = AuctionImage
    extra = 3
    fields = ['image', 'caption', 'order']

@admin.register(AuctionItem)
class AuctionItemAdmin(admin.ModelAdmin):
    list_display = ['title', 'seller', 'current_price', 'approval_status', 'is_active', 'created_at', 'end_time']
    list_filter = ['approval_status', 'is_active', 'category', 'created_at']
    search_fields = ['title', 'description', 'seller__username']
    readonly_fields = ['created_at', 'approved_by', 'approved_at']
    inlines = [AuctionImageInline]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'seller', 'description', 'category', 'image')
        }),
        ('Pricing', {
            'fields': ('starting_price', 'current_price')
        }),
        ('Timing', {
            'fields': ('end_time', 'is_active', 'created_at')
        }),
        ('Approval Status', {
            'fields': ('approval_status', 'approved_by', 'approved_at', 'rejection_reason'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['approve_auctions', 'reject_auctions', 'mark_pending']
    
    def approve_auctions(self, request, queryset):
        """Approve selected auctions"""
        updated = queryset.update(
            approval_status='approved',
            approved_by=request.user,
            approved_at=timezone.now()
        )
        self.message_user(
            request,
            f'{updated} auction(s) have been approved.',
            level=admin_messages.SUCCESS
        )
    approve_auctions.short_description = "Approve selected auctions"
    
    def reject_auctions(self, request, queryset):
        """Reject selected auctions"""
        updated = queryset.update(
            approval_status='rejected',
            approved_by=request.user,
            approved_at=timezone.now()
        )
        self.message_user(
            request,
            f'{updated} auction(s) have been rejected.',
            level=admin_messages.WARNING
        )
    reject_auctions.short_description = "Reject selected auctions"
    
    def mark_pending(self, request, queryset):
        """Mark auctions as pending review"""
        updated = queryset.update(
            approval_status='pending',
            approved_by=None,
            approved_at=None
        )
        self.message_user(
            request,
            f'{updated} auction(s) marked as pending.',
            level=admin_messages.INFO
        )
    mark_pending.short_description = "Mark as pending review"


@admin.register(Bid)
class BidAdmin(admin.ModelAdmin):
    list_display = ['bidder', 'item', 'amount', 'timestamp']
    list_filter = ['timestamp']
    search_fields = ['bidder__username', 'item__title']
    date_hierarchy = 'timestamp'

@admin.register(Watchlist)
class WatchlistAdmin(admin.ModelAdmin):
    list_display = ['user', 'item', 'added_at']
    list_filter = ['added_at']
    search_fields = ['user__username', 'item__title']
    date_hierarchy = 'added_at'

@admin.register(AuctionImage)
class AuctionImageAdmin(admin.ModelAdmin):
    list_display = ['auction', 'caption', 'order', 'uploaded_at']
    list_filter = ['uploaded_at']
    search_fields = ['auction__title', 'caption']
