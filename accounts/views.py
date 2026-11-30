from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from .models import User, Address, Wishlist
from .forms import (
    BuyerRegistrationForm,
    SellerRegistrationForm,
    UserLoginForm,
    UserProfileEditForm,
    AddressForm
)

def buyer_register_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = BuyerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to DMSD Fashion, {user.first_name}! Your buyer account is ready.")
            return redirect('dashboard:buyer_hub')
    else:
        form = BuyerRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def seller_register_view(request):
    if request.user.is_authenticated:
        if request.user.is_seller:
            return redirect('dashboard:seller_hub')

    if request.method == 'POST':
        form = SellerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Your seller application has been submitted! Our platform administrator will review and verify your boutique details shortly.")
            return redirect('dashboard:seller_hub')
    else:
        form = SellerRegistrationForm()

    return render(request, 'accounts/seller_register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        if request.user.is_platform_admin:
            return redirect('dashboard:admin_hub')
        elif request.user.is_seller:
            return redirect('dashboard:seller_hub')
        return redirect('home')

    next_url = request.GET.get('next') or request.POST.get('next')

    if request.method == 'POST':
        form = UserLoginForm(request.POST)
        if form.is_valid():
            user = form.cleaned_data['user']
            login(request, user)
            messages.success(request, f"Welcome back, {user.first_name or user.username}!")

            if next_url:
                return redirect(next_url)
            if user.is_platform_admin:
                return redirect('dashboard:admin_hub')
            elif user.is_seller:
                return redirect('dashboard:seller_hub')
            return redirect('home')
    else:
        form = UserLoginForm()

    return render(request, 'accounts/login.html', {'form': form, 'next': next_url})


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out successfully.")
    return redirect('home')


@login_required
def profile_view(request):
    if request.method == 'POST':
        form = UserProfileEditForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile details have been updated.")
            return redirect('accounts:profile')
    else:
        form = UserProfileEditForm(instance=request.user)

    return render(request, 'accounts/profile.html', {'form': form})


@login_required
def addresses_view(request):
    addresses = request.user.addresses.all().order_by('-is_default', '-created_at')
    return render(request, 'accounts/addresses.html', {'addresses': addresses})


@login_required
def address_create_view(request):
    next_url = request.GET.get('next') or request.POST.get('next')
    if request.method == 'POST':
        form = AddressForm(request.POST)
        if form.is_valid():
            address = form.save(commit=False)
            address.user = request.user
            # If user has no existing addresses, make this default
            if not request.user.addresses.exists():
                address.is_default = True
            address.save()
            messages.success(request, "New delivery address saved.")
            if next_url:
                return redirect(next_url)
            return redirect('accounts:addresses')
    else:
        form = AddressForm()

    return render(request, 'accounts/address_form.html', {'form': form, 'title': 'Add New Address', 'next': next_url})


@login_required
def address_edit_view(request, pk):
    address = get_object_or_404(Address, pk=pk, user=request.user)
    if request.method == 'POST':
        form = AddressForm(request.POST, instance=address)
        if form.is_valid():
            form.save()
            messages.success(request, "Address updated successfully.")
            return redirect('accounts:addresses')
    else:
        form = AddressForm(instance=address)

    return render(request, 'accounts/address_form.html', {'form': form, 'title': 'Edit Address'})


@login_required
def address_delete_view(request, pk):
    address = get_object_or_404(Address, pk=pk, user=request.user)
    address.delete()
    messages.success(request, "Address removed.")
    return redirect('accounts:addresses')


@login_required
def address_set_default_view(request, pk):
    address = get_object_or_404(Address, pk=pk, user=request.user)
    address.is_default = True
    address.save()
    messages.success(request, f"Default delivery address updated to {address.city}.")
    return redirect('accounts:addresses')


@login_required
def wishlist_view(request):
    items = Wishlist.objects.filter(user=request.user).select_related('product', 'product__category')
    return render(request, 'accounts/wishlist.html', {'wishlist_items': items})


@login_required
@require_POST
def toggle_wishlist_view(request, product_id):
    from products.models import Product
    product = get_object_or_404(Product, pk=product_id)
    item = Wishlist.objects.filter(user=request.user, product=product).first()
    
    if item:
        item.delete()
        added = False
        message = f"Removed {product.name} from wishlist."
    else:
        Wishlist.objects.create(user=request.user, product=product)
        added = True
        message = f"Added {product.name} to wishlist."

    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.content_type == 'application/json':
        return JsonResponse({
            'status': 'success',
            'added': added,
            'message': message,
            'count': Wishlist.objects.filter(user=request.user).count()
        })

    messages.success(request, message)
    return redirect(request.META.get('HTTP_REFERER', 'accounts:wishlist'))
