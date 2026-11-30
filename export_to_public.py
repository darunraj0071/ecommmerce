import os
import json
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from products.models import Product

prods = Product.objects.filter(is_active=True).select_related('category').prefetch_related('images')
items = []
for p in prods:
    img_url = ''
    first_img = p.images.first()
    if first_img:
        if hasattr(first_img, 'image_url') and first_img.image_url:
            img_url = first_img.image_url
        elif hasattr(first_img, 'image') and first_img.image:
            try:
                img_url = first_img.image.url
            except Exception:
                img_url = ''
    if not img_url:
        img_url = 'https://images.unsplash.com/photo-1490481651871-ab68de25d43d?w=500'

    cat_name = p.category.name if p.category else 'Fashion'
    cat_slug = p.category.slug if p.category else 'fashion'

    dept = "Footwear & Accessories"
    if any(k in cat_slug for k in ['women', 'saree', 'kurti', 'lehenga', 'dresses', 'tops']):
        dept = "Women's Fashion"
    elif any(k in cat_slug for k in ['men', 'shirt', 'suit', 'jacket', 'kurta', 'trousers']):
        dept = "Men's Fashion"
    elif any(k in cat_slug for k in ['kid', 'boy', 'girl', 'toddler', 'baby']):
        dept = "Kids' Fashion"
    elif any(k in cat_slug for k in ['footwear', 'accessor', 'handbag', 'clutch']):
        dept = "Footwear & Accessories"

    price_val = float(p.price) if p.price else 999.0
    mrp_val = float(p.original_price) if getattr(p, 'original_price', None) else round(price_val * 1.35, 2)

    items.append({
        'id': p.id,
        'name': p.name,
        'category': cat_name,
        'department': dept,
        'price': price_val,
        'mrp': mrp_val,
        'stock': p.stock,
        'image': img_url,
        'brand': p.brand or 'DMSD Luxury',
        'fabric': p.fabric or 'Premium Pure Fabric',
        'color': p.colour or 'Multicolour',
        'description': (p.description[:130] + '...') if p.description else 'Exclusive luxury collection crafted for elegance.'
    })

os.makedirs('PUBLIC', exist_ok=True)
with open('PUBLIC/products.json', 'w', encoding='utf-8') as f:
    json.dump(items, f, indent=2)

print(f"Exported {len(items)} products successfully to PUBLIC/products.json")
