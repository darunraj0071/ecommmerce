from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('razorpay/verify/', views.verify_razorpay_payment, name='verify_razorpay'),
    path('razorpay/<str:order_id>/', views.process_razorpay_view, name='process_razorpay'),
    path('success/<str:order_id>/', views.payment_success_view, name='success'),
    path('failed/<str:order_id>/', views.payment_failed_view, name='failed'),
]
