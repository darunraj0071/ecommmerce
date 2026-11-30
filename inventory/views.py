from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.db.models import Sum, Q
from django.views.decorators.http import require_POST

from products.models import Product, ProductVariant
from .models import InventoryHistory
from accounts.decorators import seller_required, admin_required

@seller_required
def seller_inventory_dashboard_view(request):
    """
    Dedicated inventory management center for sellers to track stock health,
    view low-stock warnings, and restock garments.
    """
    products = Product.objects.filter(seller=request.user).select_related('category').prefetch_related('variants', 'images').order_by('stock')
    
    total_products = products.count()
    total_stock_on_hand = products.aggregate(Sum('stock'))['stock__sum'] or 0
    low_stock_count = products.filter(stock__gt=0, stock__lt=5).count()
    out_of_stock_count = products.filter(stock=0).count()

    filter_type = request.GET.get('filter')
    if filter_type == 'low':
        products = products.filter(stock__gt=0, stock__lt=5)
    elif filter_type == 'out':
        products = products.filter(stock=0)

    context = {
        'products': products,
        'total_products': total_products,
        'total_stock_on_hand': total_stock_on_hand,
        'low_stock_count': low_stock_count,
        'out_of_stock_count': out_of_stock_count,
        'filter_type': filter_type,
    }
    return render(request, 'seller/inventory_list.html', context)


@seller_required
def seller_quick_restock_view(request, product_id):
    """
    Allows a seller (or platform admin) to instantly restock inventory units for a garment.
    Supports both POST forms and direct quick-action links.
    """
    if request.user.is_platform_admin:
        product = get_object_or_404(Product, pk=product_id)
    else:
        product = get_object_or_404(Product, pk=product_id, seller=request.user)
    
    try:
        val = request.POST.get('units_to_add') or request.POST.get('additional_stock') or request.GET.get('units_to_add') or 10
        units_to_add = int(val)
    except (ValueError, TypeError):
        units_to_add = 10

    if units_to_add <= 0:
        units_to_add = 10

    with transaction.atomic():
        old_stock = product.stock
        product.stock += units_to_add
        product.save()

        # Distribute added stock across variants
        variants = product.variants.all()
        if variants.exists():
            per_variant = max(1, units_to_add // variants.count())
            for v in variants:
                v.stock += per_variant
                v.save()

        # Create Inventory Audit Log
        InventoryHistory.objects.create(
            product=product,
            quantity_changed=units_to_add,
            balance_after=product.stock,
            change_type='RESTOCK',
            notes=f"Restocked +{units_to_add} units by {request.user.username}. Previous: {old_stock}, Current: {product.stock}"
        )

    messages.success(request, f"Successfully restocked +{units_to_add} units for '{product.name}'. New stock balance: {product.stock}.")
    
    referer = request.META.get('HTTP_REFERER')
    if referer:
        return redirect(referer)
    return redirect('inventory:seller_inventory')


@seller_required
def seller_inventory_history_view(request):
    """
    Chronological ledger of all inventory transactions for this seller's products.
    """
    logs = InventoryHistory.objects.filter(product__seller=request.user).select_related('product', 'variant').order_by('-created_at')[:50]
    return render(request, 'seller/inventory_history.html', {'logs': logs})


@admin_required
def admin_inventory_monitor_view(request):
    """
    Platform administrator view monitoring all vendor stock levels and platform alerts.
    """
    low_stock_products = Product.objects.filter(stock__lt=5).select_related('seller', 'category', 'seller__seller_profile').order_by('stock')
    recent_logs = InventoryHistory.objects.all().select_related('product', 'product__seller').order_by('-created_at')[:30]

    context = {
        'low_stock_products': low_stock_products,
        'recent_logs': recent_logs,
        'low_stock_total': low_stock_products.count(),
    }
    return render(request, 'admin_dashboard/inventory_monitor.html', context)
