from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages

def buyer_required(view_func):
    """
    Decorator for views that checks if the logged-in user is a buyer.
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.info(request, "Please log in to access this page.")
            return redirect('accounts:login')
        if not (request.user.is_buyer or request.user.is_platform_admin):
            messages.warning(request, "Access restricted to buyers.")
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return _wrapped_view


def seller_required(view_func):
    """
    Decorator for views that checks if the logged-in user is a seller.
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.info(request, "Please log in with a seller account.")
            return redirect('accounts:login')
        if not (request.user.is_seller or request.user.is_platform_admin):
            messages.error(request, "Access restricted to registered sellers.")
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return _wrapped_view


def seller_approved_required(view_func):
    """
    Decorator that checks if the seller is approved by the admin.
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.info(request, "Please log in with a seller account.")
            return redirect('accounts:login')
        if not (request.user.is_seller or request.user.is_platform_admin):
            messages.error(request, "Access restricted to registered sellers.")
            return redirect('home')
        
        # Check approval
        if request.user.is_seller:
            seller_prof = getattr(request.user, 'seller_profile', None)
            if not seller_prof or not seller_prof.is_approved:
                messages.warning(request, "Your seller account is currently pending administrative approval. You will receive listing privileges once verified.")
                return redirect('dashboard:seller_hub')
                
        return view_func(request, *args, **kwargs)
    return _wrapped_view


def admin_required(view_func):
    """
    Decorator for views that checks if the logged-in user is a platform admin.
    """
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.info(request, "Please log in with administrative privileges.")
            return redirect('accounts:login')
        if not request.user.is_platform_admin:
            messages.error(request, "Access denied: Platform Administrator privileges required.")
            return redirect('home')
        return view_func(request, *args, **kwargs)
    return _wrapped_view
