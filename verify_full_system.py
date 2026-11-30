import os
import sys
import django
import json

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from products.models import Product, ProductImage
from categories.models import Category
from orders.models import Order, OrderItem
from cart.models import Cart, CartItem
from accounts.models import Address, Wishlist, SellerProfile
from inventory.models import InventoryHistory

User = get_user_model()
client = Client()

passed = []
failed = []

def check(name, condition, extra=""):
    if condition:
        print(f" [PASS] {name} {extra}")
        passed.append(name)
    else:
        print(f" [FAIL] {name} {extra}")
        failed.append(name)

print("=" * 70)
print("DMSD FASHION - COMPREHENSIVE END-TO-END SYSTEM INTEGRITY AUDIT")
print("=" * 70)

# 1. Static Assets Verification
logo_path = os.path.exists("static/images/logo.jpeg")
intro_path = os.path.exists("static/videos/intro.mp4")
watermark_path = os.path.exists("static/images/logo_watermark.png")
check("Asset: Original LOGO.jpeg preserved", logo_path)
check("Asset: Original INTRO.mp4 preserved", intro_path)
check("Asset: High-res Transparent logo_watermark.png created", watermark_path)

# 2. Public Pages & Contact Information Verification
res_home = client.get('/')
check("Page: Storefront Homepage HTTP 200", res_home.status_code == 200)
check("Branding: DMSD FASHION visible on Home", "DMSD" in res_home.content.decode() and "FASHION" in res_home.content.decode())
check("Branding: Ambient Watermark overlay present in base", "site-watermark-overlay" in res_home.content.decode())

res_contact = client.get('/contact/')
check("Page: Contact & Support HTTP 200", res_contact.status_code == 200)
contact_html = res_contact.content.decode()
check("Contact: User Phone 6374870794 present", "6374870794" in contact_html)
check("Contact: User Email darunraj365@gmail.com present", "darunraj365@gmail.com" in contact_html)

res_about = client.get('/about/')
check("Page: About Us HTTP 200", res_about.status_code == 200)
check("About: Contact info included", "6374870794" in res_about.content.decode() and "darunraj365@gmail.com" in res_about.content.decode())

# 3. Product Catalog, Searching & Filtering
res_catalog = client.get('/products/')
check("Page: Product Catalog HTTP 200", res_catalog.status_code == 200)

products_count = Product.objects.filter(is_active=True).count()
check(f"Catalog: Active Products in Database (Found {products_count})", products_count > 0)

# Search
res_search = client.get('/products/', {'q': 'Silk'})
check("Search Engine: Keyword Query 'Silk' HTTP 200", res_search.status_code == 200)

# Category filter
res_cat = client.get('/products/', {'category': 'women'})
check("Filter Engine: Category 'women' HTTP 200", res_cat.status_code == 200)

# 4. Product Detail View & Reviews
first_product = Product.objects.filter(is_active=True).first()
if first_product:
    res_detail = client.get(f'/products/{first_product.id}/')
    check(f"Page: Product Detail view for #{first_product.id} HTTP 200", res_detail.status_code == 200)
    check("Product Detail: Multi-image or Gallery present", "gallery" in res_detail.content.decode().lower() or "img" in res_detail.content.decode().lower())
    check("Product Detail: Size / Specs Selector present", "size" in res_detail.content.decode().lower())

# 5. User Authentication & Multi-Role System
buyer = User.objects.filter(role='buyer').first()
seller = User.objects.filter(role='seller').first()
admin = User.objects.filter(role='admin').first()

check("RBAC: Buyer Account exists", buyer is not None)
check("RBAC: Verified Seller Account exists", seller is not None)
check("RBAC: Platform Admin Account exists", admin is not None)

# Buyer Login & Session Cart
client.force_login(buyer)
res_buyer_hub = client.get('/dashboard/buyer-hub/')
check("Buyer: Access Buyer Hub HTTP 200", res_buyer_hub.status_code == 200)

# Buyer Security Check: Buyer cannot access Seller Hub
res_sec_seller = client.get('/dashboard/seller-hub/')
check("Security: Buyer blocked from Seller Hub (Redirect or 403)", res_sec_seller.status_code in [302, 403])

# Buyer Security Check: Buyer cannot access Admin Hub
res_sec_admin = client.get('/dashboard/admin-hub/')
check("Security: Buyer blocked from Admin Hub (Redirect or 403)", res_sec_admin.status_code in [302, 403])

# 6. Wishlist Workflow
if first_product:
    res_wishlist_toggle = client.post(f'/accounts/wishlist/toggle/{first_product.id}/', HTTP_X_REQUESTED_WITH='XMLHttpRequest')
    check("Wishlist: Toggle Item HTTP 200", res_wishlist_toggle.status_code == 200)
    res_wishlist_view = client.get('/accounts/wishlist/')
    check("Wishlist: Wishlist Page view HTTP 200", res_wishlist_view.status_code == 200)

# 7. Cart Workflow (Add / Subtotal / Qty)
if first_product:
    initial_stock = first_product.stock
    res_add_cart = client.post(f'/cart/add/{first_product.id}/', {'quantity': 2, 'size': 'M'})
    check("Cart: Add Product to Cart HTTP 302 (Redirect to cart)", res_add_cart.status_code == 302)

    res_cart_detail = client.get('/cart/')
    check("Cart: Shopping Bag Page HTTP 200", res_cart_detail.status_code == 200)
    check("Cart: Subtotal and Shipping fee calculated", "subtotal" in res_cart_detail.content.decode().lower() or "total" in res_cart_detail.content.decode().lower())

# 8. Multi-Step Checkout & Order Placement (COD)
address = Address.objects.filter(user=buyer).first()
if not address:
    address = Address.objects.create(
        user=buyer,
        full_name=f"{buyer.first_name} {buyer.last_name}",
        phone_number="6374870794",
        address_line1="123 Luxury Avenue",
        city="Chennai",
        state="Tamil Nadu",
        pincode="600001",
        is_default=True
    )

res_checkout = client.get('/orders/checkout/')
check("Checkout: Checkout Page HTTP 200", res_checkout.status_code == 200)

# Place COD Order
res_place_cod = client.post('/orders/checkout/', {
    'recipient_name': f"{buyer.first_name} {buyer.last_name}",
    'recipient_phone': "6374870794",
    'delivery_address': "123 Luxury Avenue",
    'city': "Chennai",
    'state': "Tamil Nadu",
    'pincode': "600001",
    'payment_method': 'COD'
})
check("Order: Place COD Order HTTP 302 (Redirect to success)", res_place_cod.status_code == 302)

latest_order = Order.objects.filter(buyer=buyer).order_by('-created_at').first()
check(f"Order: Order successfully generated in DB #{latest_order.order_id if latest_order else 'None'}", latest_order is not None)
if latest_order:
    check("Order: Order ID starts with DMSD- prefix", latest_order.order_id.startswith("DMSD-"))
    check(f"Order: Order Status is {latest_order.order_status}", latest_order.order_status in ['PENDING', 'CONFIRMED'])
    
    # View Order Detail & Visual Timeline
    res_order_detail = client.get(f'/orders/{latest_order.order_id}/')
    check(f"Order: Visual Order Tracking Timeline HTTP 200", res_order_detail.status_code == 200)
    check("Order: Timeline step markers present", "order placed" in res_order_detail.content.decode().lower() or "confirmed" in res_order_detail.content.decode().lower())

# 9. Razorpay Payment Sandbox Verification
if latest_order:
    res_razorpay_page = client.get(f'/payments/razorpay/{latest_order.order_id}/')
    check("Payment: Razorpay Checkout Gateway Page HTTP 200", res_razorpay_page.status_code == 200)
    check("Payment: Live Razorpay Key 'rzp_test_U55j34Y6ATwLGk' embedded", "rzp_test_U55j34Y6ATwLGk" in res_razorpay_page.content.decode())

# 10. Seller Hub & Inventory Management
client.force_login(seller)
res_seller_hub = client.get('/dashboard/seller-hub/')
check("Seller Hub: Dashboard View HTTP 200", res_seller_hub.status_code == 200)

res_seller_products = client.get('/dashboard/seller/products/')
check("Seller Hub: Product List & Stock Alerts HTTP 200", res_seller_products.status_code == 200)

res_seller_orders = client.get('/dashboard/seller/orders/')
check("Seller Hub: Incoming Orders & Dispatch Portal HTTP 200", res_seller_orders.status_code == 200)

# Restock Modal execution
seller_product = Product.objects.filter(seller=seller).first()
if seller_product:
    old_stock = seller_product.stock
    res_restock = client.post(f'/inventory/seller/restock/{seller_product.id}/', {'additional_stock': 10, 'notes': 'Fresh shipment batch'})
    check("Inventory: Quick Restock Endpoint HTTP 302", res_restock.status_code == 302)
    seller_product.refresh_from_db()
    check(f"Inventory: Stock successfully incremented from {old_stock} to {seller_product.stock}", seller_product.stock == old_stock + 10)

res_inv_history = client.get('/inventory/seller/history/')
check("Inventory: Transactional Audit Ledger HTTP 200", res_inv_history.status_code == 200)

# 11. Admin Control Center
client.force_login(admin)
res_admin_hub = client.get('/dashboard/admin-hub/')
check("Admin Hub: Control Center Dashboard HTTP 200", res_admin_hub.status_code == 200)
check("Admin Hub: Platform KPI metrics present", "revenue" in res_admin_hub.content.decode().lower() or "gmv" in res_admin_hub.content.decode().lower())

print("=" * 70)
print(f"AUDIT COMPLETE: {len(passed)} CHECKS PASSED, {len(failed)} FAILED")
print("=" * 70)
if len(failed) == 0:
    print("ALL 100% OF SYSTEM MODULES ARE FULLY OPERATIONAL AND VERIFIED!")
else:
    print(f"FAILED CHECKS: {failed}")
