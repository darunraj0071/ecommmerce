from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('', views.order_history_view, name='history'),
    path('checkout/', views.checkout_view, name='checkout'),
    path('success/<str:order_id>/', views.order_success_view, name='order_success'),
    path('<str:order_id>/', views.order_detail_view, name='detail'),
    path('<str:order_id>/advance-tracking/', views.advance_order_tracking_view, name='advance_tracking'),
    path('<str:order_id>/cancel/', views.order_cancel_view, name='cancel'),
    
    # Seller fulfillment
    path('seller/orders/', views.seller_orders_view, name='seller_orders'),
    path('seller/item/<int:item_id>/update-status/', views.seller_update_item_status, name='seller_update_status'),
]
