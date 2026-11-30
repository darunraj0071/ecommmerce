from django.urls import path
from . import views

app_name = 'cart'

urlpatterns = [
    path('', views.cart_detail, name='detail'),
    path('add/<int:product_id>/', views.cart_add, name='add'),
    path('update/<int:item_id>/', views.cart_update_quantity, name='update'),
    path('remove/<int:item_id>/', views.cart_remove, name='remove'),
    path('move-from-wishlist/<int:product_id>/', views.cart_move_from_wishlist, name='move_from_wishlist'),
]
