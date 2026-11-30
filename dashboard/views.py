from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Sum, Count
from django.views.decorators.http import require_POST

from accounts.models import User, SellerProfile, BuyerProfile, Address, Wishlist
from accounts.decorators import admin_required, seller_required, buyer_required
from products.models import Product
from orders.models import Order, OrderItem
from payments.models import Payment
from .models import PlatformBroadcast

# ==============================================================================
# PLATFORM ADMIN DASHBOARD
# ==============================================================================

@admin_required
def admin_hub_view(request):
    total_buyers = User.objects.filter(role='buyer').count()
    total_sellers = User.objects.filter(role='seller').count()
    total_products = Product.objects.count()
    total_orders = Order.objects.count()
    
    rev = Order.objects.filter(payment_status='COMPLETED').aggregate(Sum('total_amount'))['total_amount__sum'] or 0
    total_revenue = round(rev, 2)

    pending_sellers = SellerProfile.objects.filter(is_approved=False).select_related('user')
    approved_sellers = SellerProfile.objects.filter(is_approved=True).select_related('user')
    
    pending_products = Product.objects.filter(is_approved=False).select_related('seller', 'category')
    recent_orders = Order.objects.all().select_related('buyer').order_by('-created_at')[:10]
    recent_buyers = User.objects.filter(role='buyer').order_by('-date_joined')[:10]
    all_products = Product.objects.all().select_related('seller', 'category').order_by('-created_at')[:20]
    broadcasts = PlatformBroadcast.objects.all().order_by('-created_at')

    context = {
        'total_buyers': total_buyers,
        'total_sellers': total_sellers,
        'total_products': total_products,
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'pending_sellers_count': pending_sellers.count(),
        'pending_products_count': pending_products.count(),
        'pending_sellers': pending_sellers,
        'approved_sellers': approved_sellers,
        'pending_products': pending_products,
        'recent_orders': recent_orders,
        'recent_buyers': recent_buyers,
        'all_products': all_products,
        'broadcasts': broadcasts,
        'active_broadcasts_count': broadcasts.filter(is_active=True).count(),
    }
    return render(request, 'admin_dashboard/admin_hub.html', context)


@admin_required
@require_POST
def admin_toggle_seller_approval(request, seller_id):
    seller_profile = get_object_or_404(SellerProfile, pk=seller_id)
    action = request.POST.get('action')

    if action == 'approve':
        seller_profile.is_approved = True
        seller_profile.rejection_reason = None
        seller_profile.save()
        messages.success(request, f"Boutique '{seller_profile.business_name}' approved successfully! Seller can now list products.")
    elif action == 'reject':
        reason = request.POST.get('rejection_reason', 'Does not meet boutique platform standards.')
        seller_profile.is_approved = False
        seller_profile.rejection_reason = reason
        seller_profile.save()
        messages.warning(request, f"Boutique '{seller_profile.business_name}' listing privileges revoked/rejected.")

    return redirect('dashboard:admin_hub')


@admin_required
@require_POST
def admin_toggle_product_approval(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    action = request.POST.get('action')

    if action == 'approve':
        product.is_approved = True
        product.save()
        messages.success(request, f"Product '{product.name}' approved for marketplace display.")
    elif action == 'reject':
        product.is_approved = False
        product.save()
        messages.warning(request, f"Product '{product.name}' unapproved.")

    return redirect('dashboard:admin_hub')


@admin_required
@require_POST
def admin_toggle_user_status(request, user_id):
    target_user = get_object_or_404(User, pk=user_id)
    if target_user.is_superuser:
        messages.error(request, "Superuser status cannot be modified from this control.")
        return redirect('dashboard:admin_hub')

    target_user.is_active = not target_user.is_active
    target_user.save()
    status_text = "activated" if target_user.is_active else "deactivated"
    messages.info(request, f"User account '{target_user.username}' has been {status_text}.")
    return redirect('dashboard:admin_hub')


@admin_required
@require_POST
def admin_create_broadcast(request):
    """
    Platform Admin creates an announcement or broadcast message displayed to users on login.
    """
    title = request.POST.get('title', '').strip()
    message_text = request.POST.get('message', '').strip()
    broadcast_type = request.POST.get('broadcast_type', 'info')
    target_audience = request.POST.get('target_audience', 'all')

    if title and message_text:
        PlatformBroadcast.objects.create(
            title=title,
            message=message_text,
            broadcast_type=broadcast_type,
            target_audience=target_audience,
            created_by=request.user,
            is_active=True
        )
        messages.success(request, f"Platform announcement '{title}' published successfully! It will now appear to users on login.")
    else:
        messages.error(request, "Title and message content are required to publish an announcement.")

    return redirect('dashboard:admin_hub')


@admin_required
@require_POST
def admin_toggle_broadcast(request, broadcast_id):
    """
    Toggle active/inactive status of a platform broadcast announcement.
    """
    broadcast = get_object_or_404(PlatformBroadcast, pk=broadcast_id)
    broadcast.is_active = not broadcast.is_active
    broadcast.save()
    status_str = "activated" if broadcast.is_active else "deactivated"
    messages.info(request, f"Announcement '{broadcast.title}' has been {status_str}.")
    return redirect('dashboard:admin_hub')


@admin_required
@require_POST
def admin_delete_broadcast(request, broadcast_id):
    """
    Delete a platform broadcast announcement.
    """
    broadcast = get_object_or_404(PlatformBroadcast, pk=broadcast_id)
    title = broadcast.title
    broadcast.delete()
    messages.success(request, f"Announcement '{title}' has been deleted.")
    return redirect('dashboard:admin_hub')


# ==============================================================================
# SELLER HUB DASHBOARD
# ==============================================================================

@seller_required
def seller_hub_view(request):
    seller_profile = getattr(request.user, 'seller_profile', None)
    seller_products = Product.objects.filter(seller=request.user)
    
    total_products = seller_products.count()
    seller_order_items = OrderItem.objects.filter(seller=request.user).select_related('order', 'product')
    total_orders = seller_order_items.values('order').distinct().count()
    
    sales = seller_order_items.filter(order__payment_status='COMPLETED').aggregate(Sum('total_price'))['total_price__sum'] or 0
    total_sales = round(sales, 2)

    available_stock = seller_products.aggregate(Sum('stock'))['stock__sum'] or 0
    low_stock_products = seller_products.filter(stock__lt=5).order_by('stock')
    recent_order_items = seller_order_items.order_by('-created_at')[:8]

    context = {
        'seller_profile': seller_profile,
        'total_products': total_products,
        'total_orders': total_orders,
        'total_sales': total_sales,
        'available_stock': available_stock,
        'low_stock_count': low_stock_products.count(),
        'low_stock_products': low_stock_products,
        'recent_order_items': recent_order_items,
    }
    return render(request, 'seller/seller_hub.html', context)


# ==============================================================================
# BUYER HUB DASHBOARD
# ==============================================================================

@buyer_required
def buyer_hub_view(request):
    recent_orders = Order.objects.filter(buyer=request.user).order_by('-created_at')[:5]
    total_orders_count = Order.objects.filter(buyer=request.user).count()
    wishlist_count = Wishlist.objects.filter(user=request.user).count()
    addresses_count = Address.objects.filter(user=request.user).count()
    default_address = Address.objects.filter(user=request.user, is_default=True).first()
    recent_searches = request.session.get('recent_searches', [])
    featured_products = Product.objects.filter(is_active=True, is_approved=True).order_by('-is_featured', '-created_at')[:4]

    context = {
        'recent_orders': recent_orders,
        'total_orders_count': total_orders_count,
        'wishlist_count': wishlist_count,
        'addresses_count': addresses_count,
        'default_address': default_address,
        'recent_searches': recent_searches,
        'featured_products': featured_products,
    }
    return render(request, 'buyer/buyer_hub.html', context)
