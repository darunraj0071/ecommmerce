from django import forms
from .models import Order

class CheckoutForm(forms.Form):
    PAYMENT_CHOICES = (
        ('COD', 'Cash on Delivery (Pay at your doorstep)'),
        ('RAZORPAY', 'Razorpay Online (UPI, Cards, NetBanking, Wallets)'),
    )

    address_id = forms.IntegerField(required=False, widget=forms.HiddenInput())
    
    recipient_name = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full Name'}))
    recipient_phone = forms.CharField(max_length=15, required=True, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '10-digit Mobile Number'}))
    delivery_address = forms.CharField(max_length=255, required=True, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'House / Flat / Street / Landmark'}))
    city = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'City'}))
    state = forms.CharField(max_length=100, required=True, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'State'}))
    pincode = forms.CharField(max_length=10, required=True, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '6-digit PIN code'}))
    
    payment_method = forms.ChoiceField(choices=PAYMENT_CHOICES, widget=forms.RadioSelect(attrs={'class': 'form-check-input'}))
    save_address = forms.BooleanField(required=False, initial=True, widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}))
