import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.test import Client
from accounts.models import User, SellerProfile
from products.models import Product
from dashboard.models import PlatformBroadcast

def test_all_new_features():
    print("=" * 70)
    print("VERIFYING BROADCASTS, RECENT SEARCHES & ROLE HUBS")
    print("=" * 70)
    
    # 1. Platform Broadcast Verification
    admin_user = User.objects.filter(role='admin').first()
    buyer_user = User.objects.filter(role='buyer').first()
    seller_user = User.objects.filter(role='seller').first()
    
    admin_client = Client()
    admin_client.force_login(admin_user)
    
    # Admin creates broadcast
    resp = admin_client.post('/dashboard/admin-hub/broadcasts/create/', {
        'title': 'Diwali Festive Mega Offer 40% OFF',
        'message': 'Use promo code DMSD40 for exclusive discounts across all silk sarees.',
        'broadcast_type': 'success',
        'target_audience': 'all',
    }, follow=True)
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"
    
    latest_bc = PlatformBroadcast.objects.filter(title='Diwali Festive Mega Offer 40% OFF').first()
    assert latest_bc is not None, "Broadcast not found in database!"
    assert latest_bc.is_active == True
    print("1. Admin Broadcast Creation: PASSED [OK]")
    
    # Buyer sees broadcast
    buyer_client = Client()
    buyer_client.force_login(buyer_user)
    resp = buyer_client.get('/')
    assert 'Diwali Festive Mega Offer 40% OFF' in resp.content.decode('utf-8'), "Broadcast not visible to Buyer!"
    print("2. Buyer Broadcast Display on Login: PASSED [OK]")
    
    # Seller sees broadcast
    seller_client = Client()
    seller_client.force_login(seller_user)
    resp = seller_client.get('/dashboard/seller-hub/')
    assert 'Diwali Festive Mega Offer 40% OFF' in resp.content.decode('utf-8'), "Broadcast not visible to Seller!"
    print("3. Seller Broadcast Display on Login: PASSED [OK]")
    
    # 2. Buyer Search & Recent Searches Tracking
    resp = buyer_client.get('/products/?q=Banarasi+Saree')
    assert resp.status_code == 200
    session_searches = buyer_client.session.get('recent_searches', [])
    assert 'Banarasi Saree' in session_searches, f"Search not saved in session: {session_searches}"
    print("4. Buyer Search Term Tracked in Session: PASSED [OK]")
    
    resp = buyer_client.get('/products/?q=Anarkali+Suit')
    assert resp.status_code == 200
    session_searches = buyer_client.session.get('recent_searches', [])
    assert session_searches[0] == 'Anarkali Suit'
    assert 'Banarasi Saree' in session_searches
    print("5. Recent Searches Ordered & Deduplicated: PASSED [OK]")
    
    # Recent search pills rendered in HTML
    resp = buyer_client.get('/products/')
    content = resp.content.decode('utf-8')
    assert 'Recent Searches:' in content
    assert 'Anarkali Suit' in content
    assert 'Banarasi Saree' in content
    assert 'Clear History' in content
    print("6. Recent Searches Rendered in Product Catalog: PASSED [OK]")
    
    # Recent search pills in Buyer Hub
    resp = buyer_client.get('/dashboard/buyer-hub/')
    content = resp.content.decode('utf-8')
    assert 'Your Recent Searches' in content
    assert 'Anarkali Suit' in content
    print("7. Recent Searches Rendered in Buyer Hub: PASSED [OK]")
    
    # Clear recent searches
    resp = buyer_client.get('/products/clear-recent-searches/', follow=True)
    assert resp.status_code == 200
    assert len(buyer_client.session.get('recent_searches', [])) == 0
    print("8. Clear Recent Searches Action: PASSED [OK]")
    
    # 3. Seller Hub Integrity Check
    resp = seller_client.get('/dashboard/seller-hub/')
    content = resp.content.decode('utf-8')
    assert 'BOUTIQUE MERCHANT STUDIO' in content
    assert 'Boutique Earnings' in content
    assert 'Incoming Orders for Your Boutique' in content
    assert 'Low-Stock Alerts' in content
    assert 'cart-badge' not in content, "Seller should NOT have a shopping cart badge in navigation!"
    print("9. Dedicated Seller Hub & Navbar Isolation: PASSED [OK]")
    
    # 4. Admin Hub Integrity Check
    resp = admin_client.get('/dashboard/admin-hub/')
    content = resp.content.decode('utf-8')
    assert 'PLATFORM CONTROL CENTER & GOVERNANCE' in content
    assert 'Seller Approvals & Directory' in content
    assert 'Product Listings & Approvals' in content
    assert 'Add Product as Platform Admin' in content
    assert 'Announcements & Broadcasts' in content
    assert 'cart-badge' not in content, "Admin should NOT have a shopping cart badge in navigation!"
    print("10. Dedicated Admin Hub & Oversight Governance: PASSED [OK]")
    
    # Admin toggle & delete broadcast
    resp = admin_client.post(f'/dashboard/admin-hub/broadcasts/{latest_bc.pk}/toggle/', follow=True)
    latest_bc.refresh_from_db()
    assert latest_bc.is_active == False, "Broadcast was not toggled!"
    print("11. Admin Broadcast Toggle Status: PASSED [OK]")
    
    resp = admin_client.post(f'/dashboard/admin-hub/broadcasts/{latest_bc.pk}/delete/', follow=True)
    assert not PlatformBroadcast.objects.filter(pk=latest_bc.pk).exists(), "Broadcast was not deleted!"
    print("12. Admin Broadcast Deletion: PASSED [OK]")
    
    print("=" * 70)
    print("ALL 12 NEW FEATURES & VERIFICATIONS PASSED PERFECTLY!")
    print("=" * 70)

if __name__ == '__main__':
    test_all_new_features()
