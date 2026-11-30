from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from products.models import Product, ProductVariant
from .models import Cart, CartItem

def get_or_create_cart(request):
    """
    Helper to get or create a Cart instance for logged-in user or session key.
    """
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
    else:
        if not request.session.session_key:
            request.session.create()
        cart, _ = Cart.objects.get_or_create(session_key=request.session.session_key)
    return cart


@require_POST
def cart_add(request, product_id):
    """
    Add product to cart with size, colour, and quantity validation.
    """
    product = get_object_or_404(Product, pk=product_id, is_active=True)
    size = request.POST.get('size', 'M')
    colour = request.POST.get('colour', product.colour or 'Standard')
    
    try:
        quantity = int(request.POST.get('quantity', 1))
        if quantity <= 0:
            quantity = 1
    except ValueError:
        quantity = 1

    # Check stock
    if product.stock < quantity:
        messages.error(request, f"Sorry, only {product.stock} units available in stock.")
        return redirect('products:detail', pk=product.pk)

    # Check variant stock if exists
    variant = product.variants.filter(size=size).first()
    if variant and variant.stock < quantity:
        messages.error(request, f"Size {size} currently has only {variant.stock} units in stock.")
        return redirect('products:detail', pk=product.pk)

    cart = get_or_create_cart(request)
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        size=size,
        colour=colour,
        defaults={'quantity': quantity, 'variant': variant}
    )

    if not created:
        new_qty = cart_item.quantity + quantity
        if new_qty > product.stock:
            messages.warning(request, f"Cannot add more units. Total in cart ({product.stock}) reached maximum stock.")
            cart_item.quantity = product.stock
        else:
            cart_item.quantity = new_qty
        cart_item.save()

    is_buy_now = request.POST.get('buy_now') == '1'
    total_cart_items = cart.items.count()

    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.content_type == 'application/json':
        return JsonResponse({
            'status': 'success',
            'message': f"Added {product.name} (Size: {size}) to your shopping bag.",
            'cart_count': total_cart_items,
            'is_buy_now': is_buy_now
        })

    messages.success(request, f"Added {product.name} (Size: {size}) to your bag.")
    if is_buy_now:
        return redirect('orders:checkout')
    return redirect('cart:detail')


def cart_detail(request):
    """
    Shopping cart view displaying items, subtotal, shipping, and checkout CTA.
    """
    cart = get_or_create_cart(request)
    items = cart.items.select_related('product', 'product__category').all()
    subtotal = sum(item.subtotal for item in items)
    shipping = 0 if subtotal >= 999 or subtotal == 0 else 99
    total = subtotal + shipping

    context = {
        'cart': cart,
        'cart_items': items,
        'subtotal': subtotal,
        'shipping': shipping,
        'total': total,
        'free_shipping_threshold': 999,
        'amount_needed_for_free_shipping': max(0, 999 - subtotal) if subtotal < 999 and subtotal > 0 else 0
    }
    return render(request, 'cart/cart_detail.html', context)


@require_POST
def cart_update_quantity(request, item_id):
    cart = get_or_create_cart(request)
    item = get_object_or_404(CartItem, pk=item_id, cart=cart)
    action = request.POST.get('action')

    if action == 'increase':
        if item.quantity < item.product.stock:
            item.quantity += 1
            item.save()
            messages.success(request, f"Updated quantity for {item.product.name} to {item.quantity}.")
        else:
            messages.warning(request, f"Maximum available stock ({item.product.stock}) reached.")
    elif action == 'decrease':
        if item.quantity > 1:
            item.quantity -= 1
            item.save()
            messages.info(request, f"Reduced quantity for {item.product.name} to {item.quantity}.")
        else:
            item.delete()
            messages.info(request, f"Removed {item.product.name} from your bag.")

    return redirect('cart:detail')


@require_POST
def cart_remove(request, item_id):
    cart = get_or_create_cart(request)
    item = get_object_or_404(CartItem, pk=item_id, cart=cart)
    prod_name = item.product.name
    item.delete()
    messages.info(request, f"Removed '{prod_name}' from your shopping bag.")
    return redirect('cart:detail')


@require_POST
def cart_move_from_wishlist(request, product_id):
    if not request.user.is_authenticated:
        messages.info(request, "Please sign in to move items to your cart.")
        return redirect('accounts:login')

    from accounts.models import Wishlist
    product = get_object_or_404(Product, pk=product_id, is_active=True)

    if product.stock <= 0:
        messages.error(request, f"Sorry, '{product.name}' is currently out of stock.")
        return redirect('accounts:wishlist')

    cart = get_or_create_cart(request)
    size = request.POST.get('size', 'M')
    colour = request.POST.get('colour', product.colour or 'Standard')

    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        size=size,
        colour=colour,
        defaults={'quantity': 1}
    )

    if not created and cart_item.quantity < product.stock:
        cart_item.quantity += 1
        cart_item.save()

    Wishlist.objects.filter(user=request.user, product=product).delete()
    messages.success(request, f"Moved '{product.name}' to your shopping bag.")
    return redirect('cart:detail')
