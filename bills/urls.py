from django.urls import path
from . import views

urlpatterns = [
    # Public & Auth
    path('', views.home, name='home'),
    path('register/seller/', views.register_seller, name='register_seller'),
    path('register/buyer/', views.register_buyer, name='register_buyer'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    # Seller URLs
    path('seller/dashboard/', views.seller_dashboard, name='seller_dashboard'),
    path('seller/products/', views.seller_products, name='seller_products'),
    path('seller/products/create/', views.seller_product_create, name='seller_product_create'),
    path('seller/products/<int:pk>/edit/', views.seller_product_edit, name='seller_product_edit'),
    path('seller/products/<int:pk>/delete/', views.seller_product_delete, name='seller_product_delete'),
    path('seller/bills/create/', views.seller_bill_create, name='seller_bill_create'),
    path('seller/bills/', views.seller_bills, name='seller_bills'),
    path('seller/bills/<str:bill_id>/', views.seller_bill_detail, name='seller_bill_detail'),

    # QR Scan & Verification (Public & Buyer actions)
   path('bill/<str:bill_id>/scan/', views.scan_bill, name='scan_bill'),
path('bill/<str:bill_id>/save/', views.save_bill, name='save_bill'),

# Public bill verification
path('verify/', views.verify_bill, name='verify_bill_search'),

# Verify specific bill
path('bill/<str:bill_id>/verify/', views.verify_bill, name='verify_bill'),

    # Buyer URLs
    path('buyer/dashboard/', views.buyer_dashboard, name='buyer_dashboard'),
    path('buyer/my-bills/', views.buyer_my_bills, name='buyer_my_bills'),
    path('buyer/bills/<str:bill_id>/', views.buyer_bill_detail, name='buyer_bill_detail'),
]
