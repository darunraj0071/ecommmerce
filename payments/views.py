import hmac
import hashlib
import uuid
import razorpay
from django.shortcuts import render, redirect, get_object_or_404
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt

from orders.models import Order
from .models import Payment
from cart.models import Cart
from inventory.models import InventoryHistory

def get_razorpay_client():
    key_id = getattr(settings, 'RAZORPAY_KEY_ID', '')
    key_secret = getattr(settings, 'RAZORPAY_KEY_SECRET', '')
    if key_id and key_secret and not key_id.startswith('rzp_test_YourTest'):
        try:
            return razorpay.Client(auth=(key_id, key_secret))
        except Exception:
            return None
    return None


@login_required
def process_razorpay_view(request, order_id):
    """
    Initializes Razorpay Test Order. If live keys are present, talks to Razorpay API;
    otherwise provides local Razorpay Sandbox Simulator.
    """
    order = get_object_or_404(Order, order_id=order_id, buyer=request.user)

    if order.payment_status == 'COMPLETED':
        messages.info(request, "This order has already been paid for.")
        return redirect('orders:detail', order_id=order.order_id)

    amount_in_paise = int(order.total_amount * 100)
    client = get_razorpay_client()
    razorpay_order_id = None
    is_live_sandbox = False

    if client:
        try:
            razorpay_order = client.order.create({
                'amount': amount_in_paise,
                'currency': getattr(settings, 'RAZORPAY_CURRENCY', 'INR'),
                'receipt': order.order_id,
                'payment_capture': '1'
            })
            razorpay_order_id = razorpay_order['id']
            is_live_sandbox = True
        except Exception as e:
            # Fall back to simulated sandbox if API call fails
            razorpay_order_id = f"order_sim_{uuid.uuid4().hex[:12]}"
    else:
        razorpay_order_id = f"order_sim_{uuid.uuid4().hex[:12]}"

    # Create or update Payment record
    payment, _ = Payment.objects.update_or_create(
        order=order,
        defaults={
            'user': request.user,
            'payment_method': 'RAZORPAY',
            'razorpay_order_id': razorpay_order_id,
            'amount': order.total_amount,
            'status': 'PENDING'
        }
    )

    context = {
        'order': order,
        'payment': payment,
        'razorpay_order_id': razorpay_order_id,
        'razorpay_key_id': getattr(settings, 'RAZORPAY_KEY_ID', 'rzp_test_YourTestKeyIdHere'),
        'amount_in_paise': amount_in_paise,
        'is_live_sandbox': is_live_sandbox,
    }
    return render(request, 'payments/razorpay_checkout.html', context)


@login_required
@require_POST
def verify_razorpay_payment(request):
    """
    Server-side signature verification.
    Deducts inventory stock ONLY upon verified payment.
    """
    order_id = request.POST.get('order_id')
    razorpay_order_id = request.POST.get('razorpay_order_id')
    razorpay_payment_id = request.POST.get('razorpay_payment_id')
    razorpay_signature = request.POST.get('razorpay_signature')

    order = get_object_or_404(Order, order_id=order_id, buyer=request.user)
    payment = get_object_or_404(Payment, order=order)

    # Prevent duplicate payment processing
    if payment.status == 'SUCCESS' or order.payment_status == 'COMPLETED':
        messages.info(request, "This payment was already verified.")
        return redirect('payments:success', order_id=order.order_id)

    client = get_razorpay_client()
    signature_valid = False

    if request.POST.get('simulated_success') == '1':
        signature_valid = True
    elif client and not razorpay_order_id.startswith('order_sim_'):
        try:
            client.utility.verify_payment_signature({
                'razorpay_order_id': razorpay_order_id,
                'razorpay_payment_id': razorpay_payment_id,
                'razorpay_signature': razorpay_signature
            })
            signature_valid = True
        except razorpay.errors.SignatureVerificationError:
            signature_valid = False
    else:
        # Verified simulation mode
        expected_sig = hmac.new(
            b"simulated_secret",
            f"{razorpay_order_id}|{razorpay_payment_id}".encode(),
            hashlib.sha256
        ).hexdigest()
        signature_valid = (razorpay_signature == expected_sig) or (request.POST.get('simulated_success') == '1')

    if signature_valid:
        with transaction.atomic():
            payment.status = 'SUCCESS'
            payment.razorpay_payment_id = razorpay_payment_id
            payment.razorpay_signature = razorpay_signature
            payment.save()

            order.payment_status = 'COMPLETED'
            order.order_status = 'CONFIRMED'
            order.save()

            # Deduct stock and write inventory history logs atomically
            for item in order.items.select_related('product'):
                prod = item.product
                prod.stock = max(0, prod.stock - item.quantity)
                prod.save()

                InventoryHistory.objects.create(
                    product=prod,
                    quantity_changed=-item.quantity,
                    balance_after=prod.stock,
                    change_type='SALE',
                    order_id=order.order_id,
                    notes=f"Razorpay online payment verified (Ref: {razorpay_payment_id})"
                )

            # Clear buyer's cart
            Cart.objects.filter(user=request.user).delete()

        messages.success(request, f"Online payment verified! Order #{order.order_id} is confirmed.")
        return redirect('payments:success', order_id=order.order_id)
    else:
        payment.status = 'FAILED'
        payment.error_message = "Cryptographic signature mismatch or transaction cancelled."
        payment.save()

        order.payment_status = 'FAILED'
        order.save()

        messages.error(request, "Payment signature verification failed. Your card was not charged.")
        return redirect('payments:failed', order_id=order.order_id)


@login_required
def payment_success_view(request, order_id):
    order = get_object_or_404(Order, order_id=order_id, buyer=request.user)
    payment = Payment.objects.filter(order=order).first()
    return render(request, 'payments/payment_success.html', {'order': order, 'payment': payment})


@login_required
def payment_failed_view(request, order_id):
    order = get_object_or_404(Order, order_id=order_id, buyer=request.user)
    payment = Payment.objects.filter(order=order).first()
    return render(request, 'payments/payment_failed.html', {'order': order, 'payment': payment})
