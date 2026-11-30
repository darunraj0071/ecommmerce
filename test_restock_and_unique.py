import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.test import Client
from django.db.models import Count
from accounts.models import User
from categories.models import Category
from products.models import Product
from inventory.models import InventoryHistory

def test_restock_and_unique():
    print("=" * 70)
    print("TESTING DEDUPLICATION & RESTOCK FUNCTIONALITY")
    print("=" * 70)

    # 1. Zero duplicate names in active products
    dups = list(Product.objects.filter(is_active=True).values('name').annotate(cnt=Count('id')).filter(cnt__gt=1))
    assert len(dups) == 0, f"Found duplicate names: {dups}"
    print("1. Catalog Deduplication: PASSED [0 duplicate dress names across active catalog]")

    # 2. Check no 'Boutique Chettinad' dummy items appear in active catalog
    chettinad_dummy = Product.objects.filter(is_active=True, name__startswith='Boutique Chettinad')
    assert chettinad_dummy.count() == 0, f"Found active dummy Chettinad dresses: {chettinad_dummy.count()}"
    print("2. Legacy Repeated Chettinad Dresses Inactive: PASSED [Cleaned from public view]")

    # 3. Check 100+ items per category
    parents = ['womens-fashion', 'mens-fashion', 'kids-fashion', 'footwear-accessories']
    for p in parents:
        cat = Category.objects.get(slug=p)
        child_ids = list(cat.subcategories.values_list('id', flat=True)) + [cat.id]
        cnt = Product.objects.filter(is_active=True, category_id__in=child_ids).count()
        assert cnt >= 100, f"Category {p} has only {cnt} items!"
        print(f"3. Category '{p}' unique item count: {cnt} -> PASSED [OK]")

    # 4. Test Restock Functionality
    seller = User.objects.filter(role='seller').first()
    client = Client()
    client.force_login(seller)

    sample_product = Product.objects.filter(seller=seller, is_active=True).first()
    assert sample_product is not None
    original_stock = sample_product.stock

    # Test POST restock with units_to_add = 15
    resp = client.post(f'/inventory/seller/restock/{sample_product.pk}/', {'units_to_add': 15}, follow=True)
    assert resp.status_code == 200
    sample_product.refresh_from_db()
    assert sample_product.stock == original_stock + 15, f"Expected {original_stock + 15}, got {sample_product.stock}"
    print(f"4. Quick Restock via POST (+15 units): PASSED [Stock: {original_stock} -> {sample_product.stock}]")

    # Test GET restock with units_to_add = 10
    resp_get = client.get(f'/inventory/seller/restock/{sample_product.pk}/?units_to_add=10', follow=True)
    assert resp_get.status_code == 200
    sample_product.refresh_from_db()
    assert sample_product.stock == original_stock + 25
    print(f"5. Quick Restock via Link/GET (+10 units): PASSED [Stock: {sample_product.stock}]")

    # Check InventoryHistory recorded
    latest_log = InventoryHistory.objects.filter(product=sample_product, change_type='RESTOCK').order_by('-created_at').first()
    assert latest_log is not None
    assert latest_log.quantity_changed == 10
    print("6. Inventory Audit Log Recorded: PASSED [OK]")

    # 5. Check Restock buttons render in seller templates
    resp_hub = client.get('/dashboard/seller-hub/')
    assert resp_hub.status_code == 200
    assert 'seller/restock' in resp_hub.content.decode('utf-8') or 'Restock' in resp_hub.content.decode('utf-8')
    print("7. Restock Button in Seller Hub: PASSED [OK]")

    resp_prods = client.get('/dashboard/seller/products/')
    assert resp_prods.status_code == 200
    assert 'seller/restock' in resp_prods.content.decode('utf-8')
    print("8. Restock Button in Seller Products List: PASSED [OK]")

    print("=" * 70)
    print("ALL RESTOCK & DEDUPLICATION CHECKS PASSED 100%!")
    print("=" * 70)

if __name__ == '__main__':
    test_restock_and_unique()
