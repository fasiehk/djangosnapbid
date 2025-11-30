from django.urls import path
from . import views

urlpatterns = [
    path('buyer/', views.buyer_dashboard, name='buyer-dashboard'),
    path('seller/', views.seller_dashboard, name='seller-dashboard'),
]
