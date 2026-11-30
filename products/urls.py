from django.urls import path
from . import views

app_name = 'products'

urlpatterns = [
    path('', views.product_list_view, name='list'),
    path('clear-recent-searches/', views.clear_recent_searches_view, name='clear_recent_searches'),
    path('<int:pk>/', views.product_detail_view, name='detail'),
    path('create/', views.product_create_view, name='create'),
    path('<int:pk>/edit/', views.product_edit_view, name='edit'),
    path('<int:pk>/delete/', views.product_delete_view, name='delete'),
    path('image/<int:image_id>/delete/', views.product_image_delete_view, name='image_delete'),
]
