from django.urls import path
from . import views

app_name = 'inventory'

urlpatterns = [
    path('seller/', views.seller_inventory_dashboard_view, name='seller_inventory'),
    path('seller/restock/<int:product_id>/', views.seller_quick_restock_view, name='seller_restock'),
    path('seller/history/', views.seller_inventory_history_view, name='seller_history'),
    path('admin/monitor/', views.admin_inventory_monitor_view, name='admin_monitor'),
]
