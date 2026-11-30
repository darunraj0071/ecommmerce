from django.urls import path
from . import views
from products.views import seller_products_list_view
from orders.views import seller_orders_view

app_name = 'dashboard'

urlpatterns = [
    # Admin Hub
    path('admin-hub/', views.admin_hub_view, name='admin_hub'),
    path('admin-hub/seller/<int:seller_id>/approval/', views.admin_toggle_seller_approval, name='admin_seller_approval'),
    path('admin-hub/product/<int:product_id>/approval/', views.admin_toggle_product_approval, name='admin_product_approval'),
    path('admin-hub/user/<int:user_id>/toggle-status/', views.admin_toggle_user_status, name='admin_toggle_user_status'),
    path('admin-hub/broadcasts/create/', views.admin_create_broadcast, name='admin_create_broadcast'),
    path('admin-hub/broadcasts/<int:broadcast_id>/toggle/', views.admin_toggle_broadcast, name='admin_toggle_broadcast'),
    path('admin-hub/broadcasts/<int:broadcast_id>/delete/', views.admin_delete_broadcast, name='admin_delete_broadcast'),
    
    # Seller Hub
    path('seller-hub/', views.seller_hub_view, name='seller_hub'),
    path('seller/products/', seller_products_list_view, name='seller_products'),
    path('seller/orders/', seller_orders_view, name='seller_orders'),
    
    # Buyer Hub
    path('buyer-hub/', views.buyer_hub_view, name='buyer_hub'),
]
