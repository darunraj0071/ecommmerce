from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.views.decorators.http import require_POST

from .models import Order, OrderItem
from .forms import CheckoutForm
from cart.models import Cart, CartItem
from accounts.models import Address
from inventory.models import InventoryHistory
from accounts.decorators import seller_required

@login_required
def checkout_view(request):
    """
    Checkout controller: address selection, backend pricing validation,
    and multi-vendor order generation.
    """
    cart = Cart.objects.filter(user=request.user).first()
    if not cart or not cart.items.exists():
        messages.warning(request, "Your shopping bag is empty. Please add items before checking out.")
        return redirect('cart:detail')

    cart_items = cart.items.select_related('product', 'product__seller', 'product__seller__seller_profile').all()
    
    # Calculate backend prices (never trust frontend)
    subtotal = sum(item.subtotal for item in cart_items)
    shipping = 0 if subtotal >= 999 else 99
    total_amount = subtotal + shipping

    saved_addresses = request.user.addresses.all().order_by('-is_default', '-created_at')
    default_address = saved_addresses.filter(is_default=True).first() or saved_addresses.first()

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            # Validate real stock before committing
            for item in cart_items:
                if item.product.stock < item.quantity:
                    messages.error(request, f"Cannot complete checkout. '{item.product.name}' only has {item.product.stock} units remaining.")
                    return redirect('cart:detail')

            with transaction.atomic():
                # 1. Create the Order
                order = Order.objects.create(
                    buyer=request.user,
                    recipient_name=form.cleaned_data['recipient_name'],
                    recipient_phone=form.cleaned_data['recipient_phone'],
                    delivery_address=form.cleaned_data['delivery_address'],
                    city=form.cleaned_data['city'],
                    state=form.cleaned_data['state'],
                    pincode=form.cleaned_data['pincode'],
                    payment_method=form.cleaned_data['payment_method'],
                    payment_status='PENDING',
                    order_status='CONFIRMED' if form.cleaned_data['payment_method'] == 'COD' else 'PENDING',
                    total_amount=total_amount,
                    shipping_charges=shipping
                )

                # 2. Create Multi-Vendor Order Items
                for item in cart_items:
                    OrderItem.objects.create(
                        order=order,
                        product=item.product,
                        seller=item.product.seller,
                        product_name=item.product.name,
                        size=item.size,
                        colour=item.colour,
                        quantity=item.quantity,
                        price=item.unit_price,
                        total_price=item.subtotal,
                        status='CONFIRMED' if order.payment_method == 'COD' else 'PENDING'
                    )

                # Save new address to profile if requested
                if form.cleaned_data.get('save_address') and not form.cleaned_data.get('address_id'):
                    Address.objects.create(
                        user=request.user,
                        full_name=form.cleaned_data['recipient_name'],
                        phone_number=form.cleaned_data['recipient_phone'],
                        address_line_1=form.cleaned_data['delivery_address'],
                        city=form.cleaned_data['city'],
                        state=form.cleaned_data['state'],
                        pincode=form.cleaned_data['pincode'],
                        is_default=(not saved_addresses.exists())
                    )

                # If Cash on Delivery, deduct stock immediately and clear cart
                if order.payment_method == 'COD':
                    for item in cart_items:
                        prod = item.product
                        prod.stock -= item.quantity
                        prod.save()

                        # Record in Inventory History
                        InventoryHistory.objects.create(
                            product=prod,
                            quantity_changed=-item.quantity,
                            balance_after=prod.stock,
                            change_type='SALE',
                            order_id=order.order_id,
                            notes=f"Order #{order.order_id} placed via COD"
                        )

                    # Clear cart
                    cart.items.all().delete()
                    messages.success(request, f"Order #{order.order_id} placed successfully via Cash on Delivery!")
                    return redirect('orders:order_success', order_id=order.order_id)

                # If Razorpay, proceed to payment gateway
                elif order.payment_method == 'RAZORPAY':
                    return redirect('payments:process_razorpay', order_id=order.order_id)

    else:
        initial_data = {'payment_method': 'COD'}
        if default_address:
            initial_data.update({
                'address_id': default_address.id,
                'recipient_name': default_address.full_name,
                'recipient_phone': default_address.phone_number,
                'delivery_address': f"{default_address.address_line_1} {default_address.address_line_2 or ''}".strip(),
                'city': default_address.city,
                'state': default_address.state,
                'pincode': default_address.pincode,
            })
        form = CheckoutForm(initial=initial_data)

    context = {
        'form': form,
        'cart_items': cart_items,
        'subtotal': subtotal,
        'shipping': shipping,
        'total_amount': total_amount,
        'saved_addresses': saved_addresses,
        'default_address': default_address,
    }
    return render(request, 'orders/checkout.html', context)


@login_required
def order_success_view(request, order_id):
    order = get_object_or_404(Order, order_id=order_id, buyer=request.user)
    return render(request, 'orders/order_success.html', {'order': order})


@login_required
def order_history_view(request):
    """
    Buyer's list of past and active orders.
    """
    orders = Order.objects.filter(buyer=request.user).prefetch_related('items', 'items__product').order_by('-created_at')
    return render(request, 'orders/order_history.html', {'orders': orders})


@login_required
def order_detail_view(request, order_id):
    """
    Detailed order receipt and tracking view.
    """
    order = get_object_or_404(
        Order.objects.prefetch_related('items', 'items__product', 'items__seller'),
        order_id=order_id,
        buyer=request.user
    )
    return render(request, 'orders/order_detail.html', {'order': order})


@login_required
@require_POST
def advance_order_tracking_view(request, order_id):
    """
    Realistic courier simulation controller:
    Advances order status for interactive testing and presentation (CONFIRMED -> SHIPPED -> DELIVERED).
    """
    order = get_object_or_404(Order, order_id=order_id)
    
    if order.order_status == 'PENDING':
        order.order_status = 'CONFIRMED'
    elif order.order_status == 'CONFIRMED':
        order.order_status = 'SHIPPED'
    elif order.order_status == 'SHIPPED':
        order.order_status = 'DELIVERED'
    
    order.save()
    order.items.all().update(status=order.order_status)
    messages.success(request, f"Courier Dispatch Updated: Order #{order.order_id} is now '{order.get_order_status_display()}' via Delhivery Express.")
    return redirect('orders:detail', order_id=order.order_id)


@login_required
@require_POST
def order_cancel_view(request, order_id):
    """
    Buyer cancellation: only allowed if order is PENDING or CONFIRMED.
    Restores stock atomically in database.
    """
    order = get_object_or_404(Order, order_id=order_id, buyer=request.user)

    if not order.can_cancel:
        messages.error(request, "This order cannot be cancelled as it has already been dispatched/shipped.")
        return redirect('orders:detail', order_id=order.order_id)

    with transaction.atomic():
        order.order_status = 'CANCELLED'
        order.save()

        # If stock was already deducted (COD or completed payment), restore stock
        if order.payment_method == 'COD' or order.payment_status == 'COMPLETED':
            for item in order.items.all():
                prod = item.product
                prod.stock += item.quantity
                prod.save()

                InventoryHistory.objects.create(
                    product=prod,
                    quantity_changed=item.quantity,
                    balance_after=prod.stock,
                    change_type='CANCEL_RETURN',
                    order_id=order.order_id,
                    notes=f"Restored stock via cancellation of Order #{order.order_id}"
                )

        order.items.all().update(status='CANCELLED')
        messages.info(request, f"Order #{order.order_id} has been cancelled. Inventory has been restored.")

    return redirect('orders:detail', order_id=order.order_id)


# ==============================================================================
# SELLER FULFILLMENT MANAGEMENT
# ==============================================================================

@seller_required
def seller_orders_view(request):
    """
    Displays all orders containing products belonging to this seller.
    """
    order_items = OrderItem.objects.filter(seller=request.user).select_related('order', 'product', 'order__buyer').order_by('-created_at')
    return render(request, 'seller/seller_orders.html', {'order_items': order_items})


@seller_required
@require_POST
def seller_update_item_status(request, item_id):
    """
    Seller updates the shipping/delivery status of their individual order item.
    """
    item = get_object_or_404(OrderItem, pk=item_id, seller=request.user)
    new_status = request.POST.get('status')

    if new_status in ['PENDING', 'CONFIRMED', 'SHIPPED', 'DELIVERED', 'CANCELLED']:
        item.status = new_status
        item.save()

        # Check if all items in parent order share this status to update overall order
        order = item.order
        all_items = order.items.all()
        if all(i.status == 'DELIVERED' for i in all_items):
            order.order_status = 'DELIVERED'
            order.save()
        elif any(i.status == 'SHIPPED' for i in all_items) and order.order_status != 'DELIVERED':
            order.order_status = 'SHIPPED'
            order.save()

        messages.success(request, f"Updated fulfillment status for {item.product_name} to '{item.get_status_display()}'.")
    else:
        messages.error(request, "Invalid fulfillment status requested.")

    return redirect('dashboard:seller_orders')
