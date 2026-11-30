from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('register/', views.buyer_register_view, name='register'),
    path('seller/register/', views.seller_register_view, name='seller_register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    
    # Addresses
    path('addresses/', views.addresses_view, name='addresses'),
    path('addresses/create/', views.address_create_view, name='address_create'),
    path('addresses/<int:pk>/edit/', views.address_edit_view, name='address_edit'),
    path('addresses/<int:pk>/delete/', views.address_delete_view, name='address_delete'),
    path('addresses/<int:pk>/set-default/', views.address_set_default_view, name='address_set_default'),
    
    # Wishlist
    path('wishlist/', views.wishlist_view, name='wishlist'),
    path('wishlist/toggle/<int:product_id>/', views.toggle_wishlist_view, name='toggle_wishlist'),
]
