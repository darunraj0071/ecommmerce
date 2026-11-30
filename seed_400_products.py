import os
import django
import random
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from accounts.models import User
from categories.models import Category
from products.models import Product, ProductImage, ProductVariant
from inventory.models import InventoryHistory
from orders.models import OrderItem

def run_seed():
    print("=" * 70)
    print("SEEDING 100 UNIQUE DRESSES & PRODUCTS PER CATEGORY (TOTAL 400)")
    print("=" * 70)

    # 1. Ensure Verified Seller exists
    seller = User.objects.filter(role='seller').first()
    if not seller:
        admin = User.objects.filter(role='admin').first()
        seller = admin

    # Protect products referenced in orders
    protected_ids = set(OrderItem.objects.values_list('product_id', flat=True))
    print(f"Preserving {len(protected_ids)} existing products tied to customer order records.")

    # Remove non-protected duplicate/test products
    deleted_count, _ = Product.objects.exclude(id__in=protected_ids).delete()
    print(f"Cleaned up {deleted_count} duplicate and legacy test records.")

    # Fetch Category mapping
    def get_cat(slug, parent_slug=None):
        cat = Category.objects.filter(slug=slug).first()
        if not cat and parent_slug:
            parent = Category.objects.filter(slug=parent_slug).first()
            if not parent:
                parent, _ = Category.objects.get_or_create(name=parent_slug.replace('-', ' ').title(), slug=parent_slug)
            cat, _ = Category.objects.get_or_create(name=slug.replace('-', ' ').title(), slug=slug, defaults={'parent': parent})
        return cat

    cat_women_parent = Category.objects.filter(slug='womens-fashion').first()
    cat_sarees = get_cat('womens-fashion-sarees', 'womens-fashion')
    cat_kurtis = get_cat('womens-fashion-kurtis-suits', 'womens-fashion')
    cat_lehengas = get_cat('womens-fashion-lehengas-gowns', 'womens-fashion')
    cat_western = get_cat('womens-fashion-western-dresses', 'womens-fashion')

    cat_men_parent = Category.objects.filter(slug='mens-fashion').first()
    cat_shirts = get_cat('mens-fashion-formal-casual-shirts', 'mens-fashion')
    cat_kurtas = get_cat('mens-fashion-kurtas-ethnic', 'mens-fashion')
    cat_suits = get_cat('mens-fashion-suits-blazers', 'mens-fashion')
    cat_jackets = get_cat('mens-fashion-jackets', 'mens-fashion')

    cat_kids_parent = Category.objects.filter(slug='kids-fashion').first()
    cat_girls = get_cat('kids-fashion-girls-frocks-traditional', 'kids-fashion')
    cat_boys = get_cat('kids-fashion-boys-ethnic-casual', 'kids-fashion')
    cat_baby = get_cat('kids-fashion-toddler-baby-sets', 'kids-fashion')

    cat_acc_parent = Category.objects.filter(slug='footwear-accessories').first()
    cat_handbags = get_cat('footwear-accessories-handbags-clutches', 'footwear-accessories')
    cat_footwear = get_cat('footwear-accessories-footwear', 'footwear-accessories')
    cat_acc = get_cat('footwear-accessories-fashion-accessories', 'footwear-accessories')

    # Unsplash Fashion Curated Images (High Resolution & Realistic)
    WOMEN_IMAGES = [
        "https://images.unsplash.com/photo-1610030469983-98e550d6193c?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1583391733956-3750e0ff4e8b?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1584917865442-de89df76afd3?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1617627143750-d86bc21e42bb?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1566174053879-31528523f8ae?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1515886657613-9f3515b0c78f?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1539571696357-5a69c17a67c6?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1509631179647-0177331693ae?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1490481651871-ab68de25d43d?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1496747611176-843222e1e57c?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1485230895905-ec40ba36b9bc?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1572804013309-59a88b7e92f1?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1550614000-4895a10e1bfd?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1508427953056-b00b8d78ebf5?auto=format&fit=crop&w=800&q=80",
    ]

    MEN_IMAGES = [
        "https://images.unsplash.com/photo-1620012253295-c15c429f60a6?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1602810318383-e386cc2a3ccf?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1594938298603-c8148c4dae35?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1507679799987-c73779587ccf?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1617137984095-74e4e5e3613f?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1521572267360-ee0c2909d518?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1516257984-b1b4d707412e?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1552374196-1ab2a1c593e8?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1492562080023-ab3db95bfbce?auto=format&fit=crop&w=800&q=80",
    ]

    KIDS_IMAGES = [
        "https://images.unsplash.com/photo-1622290291468-a28f7a7dc6a8?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1519457431-44ccd64a579b?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1503454537195-1dcabb73ffb9?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1514090458221-65bb69cf63e6?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1519238263530-99bdd11df2ea?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1596870230751-ebdfce98ec42?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1543332164-6e82f355badc?auto=format&fit=crop&w=800&q=80",
    ]

    ACC_IMAGES = [
        "https://images.unsplash.com/photo-1584917865442-de89df76afd3?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1548036328-c9fa89d128fa?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1566150905458-1bf1fc113f0d?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1522335789203-aabd1fc54bc9?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1535043934128-cf0b28d52f95?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1543163521-1bf539c55dd2?auto=format&fit=crop&w=800&q=80",
        "https://images.unsplash.com/photo-1576053139778-7e32f2ae3cfd?auto=format&fit=crop&w=800&q=80",
    ]

    # Helper function to generate 100 unique items
    def create_batch(category_name, items_data, default_cat, images_pool):
        created = 0
        for idx, item in enumerate(items_data):
            name = item['name']
            brand = item.get('brand', 'DMSD Couture')
            cat = item.get('cat', default_cat)
            price = Decimal(str(item['price']))
            orig_price = Decimal(str(item.get('orig_price', int(price * Decimal('1.35')))))
            fabric = item.get('fabric', 'Premium Textile')
            colour = item.get('colour', 'Imperial Gold')
            fit = item.get('fit', 'Regular Fit')
            desc = item.get('desc', f"Authentic handcrafted {name} designed with genuine {fabric} by {brand}. Suitable for festive occasions and celebrations.")
            img_url = item.get('image', images_pool[idx % len(images_pool)])

            p = Product.objects.create(
                seller=seller,
                category=cat,
                name=name,
                brand=brand,
                description=desc,
                price=price,
                original_price=orig_price,
                stock=random.randint(15, 60),
                is_approved=True,
                is_active=True,
                is_featured=(idx % 5 == 0),
                is_trending=(idx % 4 == 0),
                is_new_arrival=True,
                fabric=fabric,
                colour=colour,
                fit_type=fit,
                occasion=item.get('occasion', 'Festive / Wedding / Casual'),
                care_instructions="Dry Clean Recommended. Iron on reverse."
            )

            # Images
            ProductImage.objects.create(
                product=p,
                image_url=img_url,
                view_type='front',
                is_primary=True
            )
            # Detail image
            ProductImage.objects.create(
                product=p,
                image_url=images_pool[(idx + 1) % len(images_pool)],
                view_type='detail',
                is_primary=False
            )

            # Variants S, M, L, XL, XXL
            sizes = ['S', 'M', 'L', 'XL', 'XXL'] if 'shoes' not in name.lower() and 'bag' not in name.lower() else ['Free Size']
            for sz in sizes:
                ProductVariant.objects.create(
                    product=p,
                    size=sz,
                    colour_name=colour,
                    stock=random.randint(5, 20)
                )

            # Inventory history
            InventoryHistory.objects.create(
                product=p,
                quantity_changed=p.stock,
                balance_after=p.stock,
                change_type='RESTOCK',
                notes="Initial DMSD Fashion catalog intake."
            )
            created += 1
        print(f"-> Seeded {created} unique items in {category_name} category.")
        return created

    # Build 100 Women's Fashion items
    women_items = []
    # 25 Sarees
    saree_names = [
        ("Kanjeevaram Pure Mulberry Silk Saree", "Nalli Heritage", 8999, 12999, "Pure Mulberry Silk", "Crimson Red with Gold Zari"),
        ("Banarasi Handloom Katan Silk Saree", "Varanasi Weaves", 7499, 10999, "Katan Silk", "Emerald Green"),
        ("Mysore Crepe Silk Gold Zari Saree", "Karnataka Silks", 5999, 8500, "Crepe Silk", "Royal Purple"),
        ("Chanderi Zari Border Festive Saree", "Madhya Heritage", 3499, 4999, "Chanderi Cotton Silk", "Powder Blue"),
        ("Paithani Peacock Pallu Silk Saree", "Yeola Handlooms", 11999, 16999, "Pure Paithani Silk", "Maroon Gold"),
        ("Tussar Georgette Hand-painted Saree", "Bishnupur Craft", 4299, 5999, "Tussar Silk", "Mustard Yellow"),
        ("Organza Floral Embroidered Saree", "Sabyasachi Luxe", 6899, 9500, "Silk Organza", "Blush Pink"),
        ("Patola Double Ikat Silk Saree", "Patan Heritage", 14999, 21999, "Pure Patola Silk", "Sindoor Red"),
        ("Bandhani Silk Gharchola Saree", "Kutch Artisan", 5499, 7800, "Georgette Bandhani", "Scarlet & White"),
        ("Linen Handwoven Zari Border Saree", "Fabindia Luxe", 2999, 4200, "100% Organic Linen", "Sage Green"),
        ("Kota Doria Zari Butti Saree", "Rajasthan Weaves", 2499, 3600, "Kota Cotton Doria", "Ivory Cream"),
        ("Kasavu Kerala Golden Border Saree", "Balaramapuram", 2199, 3200, "Kerala Cotton", "Off-White & Gold"),
        ("Jamdani Floral Motif Muslin Saree", "Bengal Looms", 4799, 6800, "Fine Muslin Cotton", "Midnight Black"),
        ("Gadwal Silk Contrast Border Saree", "Gadwal Handloom", 8299, 11500, "Gadwal Silk", "Teal Blue"),
        ("Dharmavaram Temple Border Silk Saree", "Andhra Silks", 7899, 10800, "Pure Silk", "Wine Maroon"),
        ("Uppada Jamdani Light Silk Saree", "Uppada Weavers", 6499, 8999, "Uppada Silk", "Peach Gold"),
        ("Maheshwari Silk Cotton Tissue Saree", "Maheshwar Looms", 3199, 4500, "Silk Cotton", "Rose Gold"),
        ("Baluchari Mythological Border Saree", "Murshidabad Crafts", 9499, 13999, "Baluchari Silk", "Deep Navy"),
        ("Pochampally Ikat Geometric Saree", "Telangana Handloom", 5199, 7200, "Ikat Silk", "Coral Orange"),
        ("Chettinad Cotton Traditional Saree", "Karaikudi Weaves", 1899, 2699, "Chettinad Cotton", "Bottle Green"),
        ("Raw Silk Embroidered Designer Saree", "Ritu Kumar", 9899, 14500, "Raw Silk", "Champagne Gold"),
        ("Chiffon Ombre Partywear Saree", "Manish Malhotra Studio", 4599, 6500, "Pure Chiffon", "Lilac Ombre"),
        ("Tissue Silk Shimmer Cocktail Saree", "DMSD Atelier", 5799, 8200, "Tissue Silk", "Liquid Gold"),
        ("Brocade Bridal Banarasi Saree", "Vogue Heritage", 12500, 18000, "Banarasi Brocade", "Ruby Red"),
        ("Satin Silk Digital Print Saree", "Satya Paul Inspired", 3899, 5400, "Satin Silk", "Abstract Multicolor"),
    ]
    for n, b, p, op, f, c in saree_names:
        women_items.append({'name': n, 'brand': b, 'price': p, 'orig_price': op, 'fabric': f, 'colour': c, 'cat': cat_sarees})

    # 25 Lehengas & Gowns
    lehenga_names = [
        ("Bridal Velvet Embroidered Lehenga Choli", "Sabyasachi Luxe", 22999, 32999, "Micro Velvet", "Royal Maroon"),
        ("Mirror Work Georgette Flared Lehenga", "Abhinav Mishra Craft", 15499, 21999, "Georgette", "Ivory Gold"),
        ("Banarasi Silk Zari Woven Lehenga Set", "Varanasi Weaves", 11999, 16500, "Banarasi Brocade", "Magenta Pink"),
        ("Organza Hand-Embroidered Floral Lehenga", "Tarun Tahiliani", 18999, 26999, "Pure Organza", "Lavender Mist"),
        ("Sequin Embroidered Cocktail Evening Gown", "Gaurav Gupta Luxe", 14299, 19999, "Sculpted Poly-Silk", "Charcoal Slate"),
        ("Chikankari Mukaish Work Flared Lehenga", "Lucknowi Heritage", 9999, 13999, "Georgette Silk", "Pistachio Green"),
        ("Raw Silk Gota Patti Festive Lehenga", "Jaipur Royal", 8799, 12500, "Raw Silk", "Mustard Yellow"),
        ("Net Flared Ruffle Layered Party Gown", "DMSD Couture", 6499, 8999, "Soft French Net", "Burgundy Red"),
        ("Satin Crepe Pre-Draped Saree Gown", "Amit Aggarwal Style", 7999, 11200, "Satin Crepe", "Metallic Bronze"),
        ("Bandhani Silk Festive Chaniya Choli", "Kutch Craft", 6899, 9500, "Silk Bandhani", "Rani Pink & Orange"),
        ("Velvet Royal Anarkali Floor-Length Gown", "Ritu Kumar", 10999, 15500, "Silk Velvet", "Midnight Navy"),
        ("Applique Embroidered Net Reception Gown", "DMSD Exclusive", 12499, 17500, "Embroidered Net", "Champagne Beige"),
        ("Tissue Organza Flared Wedding Lehenga", "Kalki Fashion", 13999, 19500, "Tissue Organza", "Emerald Forest"),
        ("Printed Silk Flared Festive Skirt Set", "Anita Dongre", 8999, 12999, "Chanderi Silk", "Turquoise Aqua"),
        ("Zardozi Handwork Bridal Lehenga", "Manish Malhotra", 24999, 35000, "Raw Silk & Velvet", "Vermilion Red"),
        ("Tiered Tulle Ball Gown Evening Dress", "DMSD Atelier", 7499, 10500, "Layered Tulle", "Dusty Rose"),
        ("Silk Brocade Contemporary Indo-Western Gown", "JJ Valaya", 11499, 16000, "Silk Brocade", "Antique Gold"),
        ("Chanderi Foil Print Haldi Ceremony Lehenga", "Biba Luxe", 5999, 8200, "Chanderi Cotton", "Sunshine Yellow"),
        ("Embroidered Georgette Cape Gown Set", "DMSD Couture", 6999, 9800, "Georgette", "Teal Ombre"),
        ("Georgette Kalidar Anarkali Gown", "Libas Exclusive", 4999, 6999, "Viscose Georgette", "Wine Purple"),
        ("Cutwork Lace High-Slit Designer Gown", "Vogue Runway", 8499, 11999, "Corded Lace", "Classic Black"),
        ("Dori Work Georgette Sangeet Lehenga", "Frontier Raas", 9499, 13200, "Georgette", "Aqua Green"),
        ("Sequinned Mermaid Fit Reception Dress", "DMSD Runway", 9999, 14000, "Stretch Sequin", "Rose Quartz"),
        ("Zari Floral Woven Heritage Lehenga", "Pothys Exclusive", 10499, 14999, "Art Silk Brocade", "Peacock Blue"),
        ("One-Shoulder Drape Indo-Western Gown", "DMSD Label", 6199, 8700, "Pleated Satin", "Ruby Wine"),
    ]
    for n, b, p, op, f, c in lehenga_names:
        women_items.append({'name': n, 'brand': b, 'price': p, 'orig_price': op, 'fabric': f, 'colour': c, 'cat': cat_lehengas})

    # 25 Kurtis & Suits
    kurti_names = [
        ("Lucknowi Chikankari Pure Cotton Kurta Set", "Ada Chikan", 2899, 4199, "Mulmul Cotton", "Pristine White"),
        ("Chanderi Silk Straight Kurti with Pants", "Fabindia Heritage", 3299, 4699, "Chanderi Silk", "Sage Green"),
        ("Bandhani Print Anarkali Kurti with Dupatta", "Biba Classics", 2499, 3599, "Cotton Blend", "Indigo Blue"),
        ("Silk Blend Angrakha Flared Kurta Set", "W for Woman", 3799, 5299, "Silk Blend", "Maroon Crimson"),
        ("Georgette Mirror Work Sharara Suit", "Libas Royal", 4199, 5899, "Georgette", "Sunflower Yellow"),
        ("A-Line Embroidered Rayon Festive Kurti", "Aurelia", 1699, 2399, "Soft Rayon", "Teal Green"),
        ("Printed Cotton Daily Wear Kurti Combo", "DMSD Basics", 1299, 1899, "100% Cambric Cotton", "Coral Floral"),
        ("Velvet Embroidered Winter Kurta with Shawl", "Ritu Kumar", 6499, 8999, "Silk Velvet", "Midnight Navy"),
        ("Tussar Silk Hand Block Print Kurta Set", "Anokhi Handlooms", 3999, 5600, "Tussar Silk", "Ochre Gold"),
        ("Zari Yoke Straight Kurta with Cigarette Pants", "Soch Luxe", 2999, 4200, "Chanderi Blend", "Dusty Mauve"),
        ("Floral Organza Peplum Kurti with Dhoti Pants", "DMSD Couture", 3499, 4899, "Organza", "Blush Pink"),
        ("Pleated Muslin Festive Kurta Set", "Global Desi", 2699, 3799, "Pure Muslin", "Turquoise Blue"),
        ("Embroidered Silk Blend Palazzo Suit", "Biba Wedding", 4899, 6999, "Chanderi Silk", "Burgundy Wine"),
        ("Gota Patti Work Straight Kurti Set", "Jaipur Kurti", 2299, 3299, "Cotton Rayon", "Rust Orange"),
        ("Kalamkari Handblock Print Anarkali Suit", "Kalamkari Co", 2799, 3999, "Organic Cotton", "Natural Indigo"),
        ("Thread Work Georgette Kaftan Kurti", "DMSD Studio", 1999, 2799, "Georgette", "Olive Green"),
        ("Silk Brocade Yoke Festive Kurta", "W Couture", 3199, 4500, "Silk Brocade", "Royal Violet"),
        ("Khadi Cotton Minimalist Long Kurti", "Khadi India", 1499, 2199, "Handspun Khadi", "Natural Beige"),
        ("Chanderi Tiered Flared Kurta with Dupatta", "Libas Elite", 3599, 5100, "Chanderi Cotton", "Mint Green"),
        ("Embroidered Velvet Straight Cut Kurti", "DMSD Festive", 4299, 5999, "Micro Velvet", "Bottle Green"),
        ("Ajrakh Print Modal Silk Kurti", "Kutch Artisans", 2599, 3699, "Modal Silk", "Madder Red"),
        ("Tiered Angrakha Kurti with Mirror Belt", "House of Pataudi", 3399, 4799, "Viscose Rayon", "Cobalt Blue"),
        ("Zari Stripe Chanderi Silk Kurta Set", "Fabindia Classics", 3899, 5500, "Silk Chanderi", "Champagne Cream"),
        ("Front-Slit Kurti with Embroidered Palazzos", "Aurelia Gold", 2699, 3800, "Poly Georgette", "Plum Purple"),
        ("Handloom Cotton Asymmetrical Tunic Kurti", "Taavi Sustainable", 1799, 2499, "Ikat Cotton", "Charcoal Grey"),
    ]
    for n, b, p, op, f, c in kurti_names:
        women_items.append({'name': n, 'brand': b, 'price': p, 'orig_price': op, 'fabric': f, 'colour': c, 'cat': cat_kurtis})

    # 25 Western Dresses & Casual Wear
    western_names = [
        ("Floral Tiered Bohemian Maxi Dress", "Zara Runway", 3499, 4999, "Georgette", "Floral Multi"),
        ("Satin Slip Evening Midi Dress", "Mango Luxe", 2999, 4299, "Silk Satin", "Emerald Green"),
        ("Pleated A-Line Cocktail Dress", "H&M Premium", 2799, 3999, "Pleated Chiffon", "Ruby Red"),
        ("Linen Wrap Summer Day Dress", "Massimo Dutti", 3899, 5499, "100% Pure Linen", "Sand Khaki"),
        ("Bodycon Square Neck Midi Dress", "DMSD Studio", 2199, 3100, "Ribbed Cotton Blend", "Classic Black"),
        ("Embroidered Cotton Broderie Dress", "Forever New", 4499, 6200, "Schiffli Cotton", "Pristine White"),
        ("Printed Shirt Dress with Tie Belt", "Vero Moda", 2399, 3399, "Viscose Rayon", "Polka Dot Navy"),
        ("Tiered Ruffle Chiffon Sundress", "DMSD Fashion", 1999, 2800, "Chiffon", "Lavender Mist"),
        ("Velvet Off-Shoulder Bodycon Dress", "Club L London", 3699, 5199, "Stretch Velvet", "Wine Burgundy"),
        ("Asymmetrical Hem Silk Midi Dress", "DMSD Runway", 4199, 5899, "Crepe Silk", "Teal Blue"),
        ("Denim Utility Shirt Dress with Pockets", "Levi's", 2899, 4100, "100% Cotton Denim", "Indigo Blue"),
        ("Sequinned Halter Neck Party Dress", "DMSD Glam", 4999, 6999, "Sequinned Mesh", "Rose Gold"),
        ("Cotton Poplin Smocked Midi Dress", "AND Fashion", 2599, 3699, "Cotton Poplin", "Sky Blue"),
        ("Boho Print Kimono Sleeve Dress", "Label Ritu Kumar", 5499, 7800, "Crepe Viscose", "Terracotta"),
        ("High-Low Hem Satin Prom Dress", "DMSD Exclusive", 4799, 6700, "Satin Poly", "Blush Pink"),
        ("Flared Puff Sleeve Skater Dress", "Only", 1799, 2499, "Cotton Blend", "Lemon Yellow"),
        ("Ribbed Knit Mock Neck Sweater Dress", "H&M Trend", 3199, 4499, "Wool Blend Knit", "Mocha Brown"),
        ("Geometric Print Shift Workwear Dress", "Marks & Spencer", 2999, 4200, "Crepe", "Monochrome Black/White"),
        ("Cutout Waist Bandage Midi Dress", "DMSD Elite", 3799, 5300, "Rayon Spandex", "Cobalt Blue"),
        ("Embroidered Tulle Romantic Sundress", "Needle & Thread Style", 5899, 8200, "Embroidered Tulle", "Soft Peach"),
        ("Sleeveless Trench Belted Dress", "Zara Woman", 3999, 5600, "Cotton Twill", "Beige Camel"),
        ("Drop Waist Ruffled Cotton Frock", "DMSD Basics", 1899, 2699, "Organic Cotton", "Olive Mint"),
        ("Floral Jacquard Fit & Flare Dress", "Ted Baker Inspired", 4699, 6500, "Jacquard Woven", "Midnight Floral"),
        ("Tiered Halter Neck Resort Dress", "DMSD Luxe", 3299, 4600, "Rayon Chiffon", "Sunset Coral"),
        ("One-Shoulder Pleated Cocktail Gown", "DMSD Runway", 5199, 7300, "Metallic Pleat", "Champagne Silver"),
    ]
    for n, b, p, op, f, c in western_names:
        women_items.append({'name': n, 'brand': b, 'price': p, 'orig_price': op, 'fabric': f, 'colour': c, 'cat': cat_western})

    create_batch("Women's Fashion", women_items, cat_sarees, WOMEN_IMAGES)

    # 100 Men's Fashion items
    men_items = []
    # 25 Shirts
    shirt_names = [
        ("Egyptian Giza Cotton Formal Slim Shirt", "Raymond Reserve", 2899, 4199, "100% Giza Cotton", "Pristine White"),
        ("Supima Cotton Royal Blue Oxford Shirt", "Louis Philippe", 2499, 3599, "Supima Cotton", "Royal Blue"),
        ("Mandarin Collar Pure Linen Summer Shirt", "Linen Club", 2999, 4299, "100% Pure Linen", "Sand Khaki"),
        ("Herringbone Twill Luxury Business Shirt", "Van Heusen", 2199, 3199, "Cotton Twill", "Powder Blue"),
        ("Satin Silk Festive Partywear Shirt", "DMSD Luxe", 2699, 3899, "Satin Poly-Silk", "Midnight Black"),
        ("Chambray Indigo Casual Denim Shirt", "Levi's", 2399, 3399, "Chambray Denim", "Indigo Washed"),
        ("Micro Print Premium Semi-Formal Shirt", "Arrow New York", 1999, 2899, "Cotton Stretch", "Navy Geometric"),
        ("Hawaiian Printed Resort Casual Shirt", "DMSD Vacation", 1699, 2499, "Viscose Rayon", "Tropical Botanical"),
        ("Classic Plaid Flannel Check Shirt", "Wrangler", 1899, 2699, "Brushed Cotton Flannel", "Burgundy Plaid"),
        ("Pinstripe Tailored Office Shirt", "Peter England", 1499, 2199, "Cotton Poly Blend", "Light Grey Stripe"),
        ("Khadi Cotton Handspun Casual Shirt", "Khadi India", 1599, 2299, "Handspun Khadi", "Natural Ecru"),
        ("Textured Dobby Spread Collar Shirt", "Blackberrys", 2299, 3299, "Cotton Dobby", "Lavender Mist"),
        ("Spread Collar Tuxedo Shirt with Studs", "Raymond Luxe", 3499, 4999, "Sea Island Cotton", "Formal White"),
        ("Linen Cotton Striped Casual Shirt", "Fabindia Classics", 2299, 3200, "Linen Cotton", "Olive Striped"),
        ("Corduroy Winter Button-Down Shirt", "DMSD Casuals", 2199, 3100, "Fine Wale Corduroy", "Camel Tan"),
        ("Double Pocket Military Cargo Shirt", "Superdry Inspired", 2499, 3500, "Heavy Cotton Twill", "Army Olive"),
        ("Cuban Collar Summer Beach Shirt", "Zara Man", 1999, 2799, "Tencel Linen", "Mustard Yellow"),
        ("Houndstooth Print Tailored Shirt", "Park Avenue", 1799, 2599, "Cotton Blend", "Monochrome"),
        ("Supima Sateen Glossy Evening Shirt", "DMSD Exclusive", 2799, 3999, "Supima Sateen", "Emerald Deep"),
        ("Washed Linen Casual Slub Shirt", "Massimo Dutti", 3299, 4600, "French Linen", "Sky Blue"),
        ("Windowpane Check Executive Shirt", "Allen Solly", 1699, 2400, "Cotton Rich", "White & Navy"),
        ("Band Collar Raw Silk Ethnic Shirt", "Manyavar Heritage", 2999, 4200, "Raw Silk Blend", "Ruby Maroon"),
        ("Short Sleeve Polo Knit Button Shirt", "Lacoste Style", 2199, 3100, "Pique Cotton", "Forest Green"),
        ("Wrinkle-Free Non-Iron Formal Shirt", "Van Heusen Perma-Press", 2499, 3600, "Treated Cotton", "Soft Pink"),
        ("Indigo Dabu Handblock Printed Shirt", "Taavi Earth", 1899, 2699, "Handblock Cotton", "Indigo White"),
    ]
    for n, b, p, op, f, c in shirt_names:
        men_items.append({'name': n, 'brand': b, 'price': p, 'orig_price': op, 'fabric': f, 'colour': c, 'cat': cat_shirts})

    # 25 Kurtas & Ethnic Wear
    kurta_names = [
        ("Lucknowi Chikankari Embroidered Silk Kurta", "Manyavar Elite", 4499, 6499, "Silk Blend", "Ivory Cream"),
        ("Tussar Silk Festive Kurta with Dhoti Set", "Fabindia Heritage", 5999, 8500, "Tussar Silk", "Mustard Gold"),
        ("Jacquard Nehru Jacket with Kurta Pajama", "Swayamwar Luxe", 6899, 9899, "Brocade Jacquard", "Royal Navy Gold"),
        ("Bandhgala Jodhpuri Silk Ethnic Suit", "Raymond Ethnics", 8999, 12999, "Raw Silk", "Imperial Wine"),
        ("Chanderi Zari Embroidered Pathani Suit", "House of Pataudi", 3999, 5699, "Chanderi Silk", "Olive Green"),
        ("Linen Slub Short Kurta for Men", "Fabindia Classics", 1899, 2699, "100% Linen", "Peach Coral"),
        ("Embroidered Mirror Work Sangeet Kurta", "DMSD Royal", 4999, 7100, "Georgette with Linings", "Emerald Green"),
        ("Raw Silk Traditional Dhoti Kurta Set", "Ramraj Cotton", 3299, 4699, "Pure Raw Silk", "Off-White & Gold"),
        ("Printed Cotton Angrakha Kurta Pajama", "Biba Men", 2499, 3500, "Cambric Cotton", "Teal Motif"),
        ("Thread Work Silk Sherwani Kurta Set", "Kalaniketan", 7499, 10500, "Benarasi Silk", "Rose Quartz"),
        ("Zardozi Hand Embroidered Wedding Kurta", "Manyavar Mohey", 8499, 11999, "Art Silk Velvet", "Midnight Black"),
        ("Geometric Ikat Handloom Mens Kurta", "Taavi Handlooms", 1699, 2399, "Handloom Ikat", "Navy Rust"),
        ("Asymmetrical Hem Modern Indo-Western Kurta", "Antar Agni Inspired", 3699, 5200, "Cotton Silk", "Charcoal Slate"),
        ("Draped Kurta with Embroidered Waistcoat", "DMSD Couture", 5499, 7800, "Georgette Silk", "Burgundy Red"),
        ("Floral Embroidered Chanderi Kurta", "Tasva by Tarun Tahiliani", 5199, 7300, "Chanderi Silk", "Mint Green"),
        ("Solid Khadi Band Collar Long Kurta", "Khadi Gramodyog", 1299, 1899, "Handloom Khadi", "Saffron Orange"),
        ("Banarasi Brocade Sleeveless Nehru Jacket", "Manyavar", 2999, 4200, "Banarasi Brocade", "Antique Gold"),
        ("Sequin Highlight Festive Kurta Pajama", "DMSD Celebrations", 4299, 6100, "Silk Viscose", "Deep Purple"),
        ("Hand Block Print Summer Short Kurta", "Anokhi Men", 1599, 2299, "Mulmul Cotton", "Indigo Blue"),
        ("Silk Pathani Kurta with Salwar", "Royal Heritage", 3799, 5400, "Art Silk", "Jet Black"),
        ("Embossed Self-Design Wedding Kurta", "Sabyasachi Men", 9999, 14000, "Raw Matka Silk", "Champagne Gold"),
        ("Cowl Drape Modern Mens Kurta", "DMSD Studio", 3499, 4999, "Rayon Crepe", "Taupe Grey"),
        ("Gota Patti Border Festival Kurta", "Jaipur Royal", 2799, 3999, "Cotton Silk", "Sunshine Yellow"),
        ("Linen Blend Casual Festive Kurta", "Peter England Ethnics", 1999, 2799, "Linen Blend", "Sky Blue"),
        ("Velvet Embroidered Bandhgala Waistcoat", "DMSD Bespoke", 4199, 5999, "Micro Velvet", "Royal Maroon"),
    ]
    for n, b, p, op, f, c in kurta_names:
        men_items.append({'name': n, 'brand': b, 'price': p, 'orig_price': op, 'fabric': f, 'colour': c, 'cat': cat_kurtas})

    # 25 Suits & Blazers
    suit_names = [
        ("Italian Wool 3-Piece Executive Tuxedo", "Raymond Bespoke", 15999, 22999, "Italian Merino Wool", "Midnight Navy"),
        ("Classic Two-Button Slim Fit Charcoal Suit", "Van Heusen Premiere", 10999, 15499, "Poly-Wool Stretch", "Charcoal Grey"),
        ("Velvet Royal Evening Tuxedo Jacket", "Manish Malhotra Mens", 12499, 17999, "Silk Velvet", "Burgundy Wine"),
        ("Tweed Herringbone Winter Blazer", "Blackberrys Luxe", 6999, 9899, "Tweed Wool Blend", "Earth Brown"),
        ("Linen Unstructured Summer Casual Blazer", "Massimo Dutti", 5499, 7899, "100% French Linen", "Sand Beige"),
        ("Double Breasted Power Business Blazer", "Louis Philippe", 7999, 11299, "Wool Poly Twill", "Cobalt Blue"),
        ("Jodhpuri Bandhgala Royal Heritage Suit", "Raghavendra Rathore", 14499, 20500, "Raw Silk Wool", "Jet Black"),
        ("Checked Houndstooth British Blazer", "Marks & Spencer", 5999, 8500, "Wool Blend", "Grey Houndstooth"),
        ("Peak Lapel Satin Collar Wedding Tuxedo", "DMSD Haute", 13999, 19800, "Sateen Poly-Wool", "Obsidian Black"),
        ("Cotton Corduroy Casual Winter Blazer", "Zara Man", 4799, 6800, "Cotton Corduroy", "Forest Green"),
        ("Modern Mandarin Collar Suit Set", "Park Avenue", 8499, 11999, "Micro Stretch Poly", "Deep Slate"),
        ("Checked Tailored 2-Piece Business Suit", "Arrow Bespoke", 9499, 13500, "Merino Wool Blend", "Navy Windowpane"),
        ("Embroidered Collar Royal Sherwani Suit", "Manyavar Groom", 18999, 26999, "Silk Brocade", "Ivory Gold"),
        ("Khadi Silk Tailored Indo-Western Blazer", "Fabindia Luxe", 4999, 7100, "Khadi Silk", "Mustard Tan"),
        ("Seersucker Striped Summer Blazer", "Brooks Brothers Style", 5199, 7400, "Cotton Seersucker", "Blue & White"),
        ("Shawl Lapel Cocktail Party Blazer", "DMSD Runway", 6499, 9200, "Satin Jacquard", "Metallic Silver"),
        ("Slim Fit Burgundy Textured Dinner Jacket", "DMSD Bespoke", 7199, 10200, "Textured Poly-Viscose", "Ruby Burgundy"),
        ("Semi-Formal Denim Trucker Style Blazer", "Levi's Tailored", 3999, 5600, "Cotton Twill Denim", "Dark Wash"),
        ("Single-Breasted Classic Black Formal Suit", "Peter England Elite", 6999, 9999, "Poly-Viscose", "Jet Black"),
        ("Camel Wool Overcoat Style Winter Blazer", "H&M Premium", 8999, 12800, "Wool Blend", "Camel Tan"),
        ("Floral Jacquard Runway Party Blazer", "DMSD Glam", 5899, 8400, "Brocade Jacquard", "Gold on Black"),
        ("Lightweight Travel Wrinkle-Free Blazer", "Uniqlo AirSense Style", 4299, 6100, "Performance Stretch", "Matte Navy"),
        ("Double-Breasted Linen Summer Suit", "DMSD Atelier", 8999, 12999, "Pure Linen", "Off-White Cream"),
        ("Windowpane Check Slim Cut Blazer", "Blackberrys", 5499, 7800, "Viscose Wool", "Tan Check"),
        ("Satin Lapel Formal 3-Piece Wedding Suit", "Raymond Ceremony", 16999, 24000, "Superfine Wool", "Royal Sapphire"),
    ]
    for n, b, p, op, f, c in suit_names:
        men_items.append({'name': n, 'brand': b, 'price': p, 'orig_price': op, 'fabric': f, 'colour': c, 'cat': cat_suits})

    # 25 Casuals, Trousers & T-Shirts
    casual_names = [
        ("Supima Cotton Crew Neck Minimalist T-Shirt", "DMSD Basics", 899, 1399, "100% Supima Cotton", "Pristine White"),
        ("Heavyweight 240 GSM Oversized Streetwear Tee", "DMSD Street", 1199, 1799, "Heavyweight Combed Cotton", "Charcoal Black"),
        ("Waffle Knit Textured Henley T-Shirt", "H&M Casual", 1299, 1899, "Waffle Cotton", "Olive Green"),
        ("Pique Mercerised Cotton Classic Polo", "Lacoste Inspired", 1699, 2499, "Mercerised Cotton", "Navy Blue"),
        ("Chino Tailored Slim Fit Stretch Trousers", "Dockers", 2199, 3199, "Cotton Twill Stretch", "Khaki Beige"),
        ("Gurkha Pleated Waist Sartorial Trousers", "DMSD Bespoke", 2799, 3999, "Wool Blend", "Steel Grey"),
        ("Linen Drawstring Relaxed Beach Pants", "Massimo Dutti", 2499, 3599, "100% Linen", "Natural Ecru"),
        ("Six-Pocket Military Tactical Cargo Pants", "Superdry", 2899, 4100, "Heavy Cotton Ripstop", "Army Green"),
        ("Selvedge Raw Denim Slim Tapered Jeans", "Levi's 511", 3499, 4999, "Raw Selvedge Denim", "Rigid Indigo"),
        ("Striped Drop-Shoulder Casual T-Shirt", "Zara Man", 999, 1499, "Cotton Blend", "Navy & Ecru"),
        ("Acid Wash Vintage Graphic T-Shirt", "DMSD Vintage", 1099, 1600, "Cotton", "Washed Grey"),
        ("French Terry Cotton Relaxed Joggers", "Nike Sportswear Style", 1999, 2899, "French Terry", "Heather Grey"),
        ("Formal Micro-Houndstooth Office Trousers", "Van Heusen", 1899, 2699, "Poly Viscose", "Dark Navy"),
        ("Velvet Track Jacket & Pant Lounge Set", "DMSD Luxe", 3999, 5600, "Micro Velvet", "Midnight Black"),
        ("Solid Zipper Polo Collar T-Shirt", "U.S. Polo Assn", 1499, 2199, "Pique Cotton", "Burgundy Red"),
        ("Double-Pleated Wide Leg Casual Chinos", "Uniqlo U Inspired", 2399, 3400, "Cotton Twill", "Dark Brown"),
        ("Linen Mandarin Collar Henley Popover", "Linen Club", 1999, 2800, "Linen Cotton", "Mint Green"),
        ("Stretch Denim Distressed Casual Jeans", "Flying Machine", 1799, 2599, "Stretch Denim", "Light Ice Wash"),
        ("Fleece Lined Winter Casual Sweatshirt", "Gap Casuals", 1899, 2700, "Cotton Fleece", "Forest Green"),
        ("Performance 4-Way Stretch Commuter Pant", "Lululemon Inspired", 3199, 4500, "Technical Nylon Stretch", "Matte Obsidian"),
        ("Colorblock Urban Streetwear Windbreaker", "DMSD Active", 2699, 3899, "Water-Resistant Nylon", "Cobalt & White"),
        ("Mock Neck Long Sleeve Thermal Tee", "DMSD Basics", 1199, 1700, "Ribbed Modal", "Coffee Brown"),
        ("Cropped Tailored Smart Casual Trousers", "Zara Man", 2299, 3300, "Poly Rayon", "Charcoal Check"),
        ("Organic Bamboo Cotton Breathable Tee", "Taavi Eco", 999, 1499, "Bamboo Cotton", "Sage Green"),
        ("Classic Harrington Jacket with Tartan Lining", "Baracuta Style", 4499, 6400, "Cotton Twill", "Navy Blue"),
    ]
    for n, b, p, op, f, c in casual_names:
        men_items.append({'name': n, 'brand': b, 'price': p, 'orig_price': op, 'fabric': f, 'colour': c, 'cat': cat_jackets})

    create_batch("Men's Fashion", men_items, cat_shirts, MEN_IMAGES)

    # 100 Kids' Fashion items
    kids_items = []
    # 25 Girls' Frocks
    girl_frocks = [
        ("Tulle Butterfly Party Frock with Headband", "Hopscotch Princess", 1899, 2699, "Soft Net Tulle", "Powder Pink"),
        ("Floral Organza Birthday Princess Gown", "Little Stars", 2499, 3599, "Silk Organza", "Baby Blue"),
        ("Velvet Ruffle Winter Party Frock", "Mothercare", 2199, 3199, "Micro Velvet", "Ruby Red"),
        ("Cotton Schiffli Summer Sleeveless Dress", "Mini Klub", 1299, 1899, "Schiffli Cotton", "Pristine White"),
        ("Sequinned Flared Festive Ball Frock", "DMSD Kids", 2299, 3299, "Sequin Net", "Rose Gold"),
        ("Tiered Rainbow Pastel Sundress", "H&M Kids", 1499, 2199, "Soft Georgette", "Pastel Rainbow"),
        ("Embroidered Silk Yoke Party Frock", "Fabindia Kids", 1999, 2899, "Silk Cotton", "Teal Gold"),
        ("Polka Dot Retro Vintage Swing Frock", "GAP Kids", 1399, 1999, "Cotton Poplin", "Red & White Dots"),
        ("Lace Bow Detail Christening Dress", "DMSD Little", 2799, 3999, "French Lace", "Ivory Cream"),
        ("Denim Pinafore Dress with Striped Tee", "Zara Kids", 1699, 2400, "Cotton Denim", "Indigo Blue"),
        ("Velvet Festive Gown with Satin Sash", "Nino Bambino", 2599, 3700, "Silk Velvet", "Emerald Green"),
        ("Floral Daisy Print Cotton Day Frock", "FirstCry Exclusive", 899, 1299, "100% Cotton", "Lemon Yellow"),
        ("Glitter Stars Navy Blue Evening Frock", "Hopscotch", 1799, 2599, "Glitter Net", "Midnight Navy"),
        ("Drop Waist Plaid Casual School Dress", "Carter's", 1199, 1699, "Cotton Flannel", "Classic Tartan"),
        ("Organza Ruffle Collar Tea Party Frock", "DMSD Junior", 2099, 2999, "Organza", "Lilac Purple"),
        ("Embroidered Mirror Work Ethnic Frock", "Biba Girls", 2399, 3400, "Chanderi Cotton", "Sunshine Yellow"),
        ("Smocked Bodice Floral Garden Dress", "Marks & Spencer Kids", 1599, 2299, "Cotton Voile", "Blush Floral"),
        ("Satin Bow Wedding Flower Girl Dress", "DMSD Couture", 2999, 4200, "Duchess Satin", "Champagne Beige"),
        ("Tiered Ruffle Cotton Halter Sundress", "Mango Kids", 1499, 2100, "Soft Cotton", "Coral Peach"),
        ("Sparkle Snowflake Holiday Velvet Frock", "Gymboree", 2299, 3200, "Velvet Mesh", "Ice Blue"),
        ("Striped Nautical Cotton Sailor Dress", "United Colors of Benetton", 1399, 1999, "Organic Cotton", "Navy White"),
        ("Printed Muslin Breathable Toddler Frock", "Babyhug", 799, 1199, "Pure Muslin", "Mint Green"),
        ("Peplum Waist Lace Occasion Dress", "DMSD Kids", 1899, 2699, "Cotton Lace", "Dusty Pink"),
        ("Butterfly Applique Frill Sleeve Frock", "Hopscotch", 1699, 2400, "Soft Mesh", "Lavender"),
        ("Zari Border Jacquard Festive Frock", "Pothys Kids", 1999, 2800, "Art Silk", "Rani Pink"),
    ]
    for n, b, p, op, f, c in girl_frocks:
        kids_items.append({'name': n, 'brand': b, 'price': p, 'orig_price': op, 'fabric': f, 'colour': c, 'cat': cat_girls})

    # 25 Girls' Traditional & Ethnic
    girl_ethnic = [
        ("Kanjeevaram Silk Pattu Pavadai Set", "Nalli Junior", 3499, 4999, "Pure Silk", "Mustard & Maroon"),
        ("Banarasi Brocade Kids Lehenga Choli", "Varanasi Kids", 2899, 4199, "Banarasi Silk", "Royal Blue Gold"),
        ("Mirror Work Georgette Chaniya Choli", "Jaipur Crafts", 2299, 3299, "Georgette", "Rani Pink"),
        ("Lucknowi Chikankari Girls Anarkali Suit", "Biba Girls", 2699, 3899, "Cotton Silk", "Pistachio Green"),
        ("Velvet Embroidered Festive Kurti Sharara", "DMSD Little Diva", 3199, 4500, "Micro Velvet", "Burgundy Red"),
        ("Chanderi Foil Print Anarkali Gown", "Aurelia Girls", 1999, 2899, "Chanderi Silk", "Teal Aqua"),
        ("Bandhani Silk Ghagra Choli Set", "Kutch Artisans", 2499, 3500, "Silk Bandhani", "Scarlet Orange"),
        ("Organza Flared Floral Lehenga Choli", "Hopscotch Couture", 2799, 3999, "Silk Organza", "Pastel Peach"),
        ("Gota Patti Traditional Salwar Kameez", "Fabindia Girls", 2199, 3100, "Pure Cotton", "Sunshine Yellow"),
        ("South Silk Angavastram Pattu Pavadai", "Ramraj Little", 2999, 4200, "Art Silk", "Emerald & Gold"),
        ("Ruffle Dupatta Designer Lehenga Set", "DMSD Junior", 2899, 4100, "Soft Georgette", "Lavender Mist"),
        ("Zari Floral Woven Pavadai Sattai Set", "Chennai Silks", 1899, 2699, "Jacquard Silk", "Magenta Green"),
        ("Chikankari Peplum Kurti with Dhoti Pants", "Little Muffet", 2399, 3400, "Mulmul Cotton", "Baby Pink"),
        ("Embroidered Net Reception Lehenga Gown", "DMSD Kids", 3599, 5100, "Soft Net", "Champagne Gold"),
        ("Thread Work Kurta Sharara Festive Set", "Libas Kids", 2099, 2999, "Georgette", "Wine Purple"),
        ("Printed Cotton Haldi Ceremony Lehenga", "Hopscotch", 1699, 2399, "Cotton Cambric", "Bright Yellow"),
        ("Silk Brocade Sleeveless Kurti Palazzo Set", "W Girls", 2299, 3200, "Silk Brocade", "Peacock Blue"),
        ("Handloom Ikat Traditional Frock Suit", "Taavi Junior", 1499, 2100, "Ikat Cotton", "Red Black"),
        ("Sequin Embroidered Sangeet Crop Top Skirt", "DMSD Stars", 2999, 4200, "Sequin Georgette", "Rose Gold"),
        ("Paithani Border Silk Pattu Pavadai", "Yeola Crafts", 3799, 5400, "Paithani Silk", "Purple Gold"),
        ("Floral Digital Print Organza Lehenga", "Kalki Kids", 3299, 4600, "Organza", "Mint Floral"),
        ("Velvet Yoke Anarkali with Net Dupatta", "DMSD Couture", 2899, 4100, "Silk Velvet", "Midnight Navy"),
        ("Kasavu Golden Border Kerala Pattu Set", "Balaramapuram Kids", 1799, 2500, "Kerala Cotton", "Off-White Gold"),
        ("Tiered Bandhani Kurti with Gharara", "Biba Girls", 2499, 3500, "Viscose Rayon", "Rust Orange"),
        ("Raw Silk Hand Embroidered Wedding Lehenga", "Sabyasachi Kids Inspired", 4499, 6400, "Raw Silk", "Crimson Red"),
    ]
    for n, b, p, op, f, c in girl_ethnic:
        kids_items.append({'name': n, 'brand': b, 'price': p, 'orig_price': op, 'fabric': f, 'colour': c, 'cat': cat_girls})

    # 25 Boys' Ethnic & Festive Wear
    boy_ethnic = [
        ("Boys Silk Kurta Dhoti Set with Angavastram", "Ramraj Cotton", 1899, 2699, "Pure Silk Cotton", "Off-White & Gold"),
        ("Brocade Nehru Jacket with Kurta Pajama", "Manyavar Kids", 2999, 4299, "Brocade Jacquard", "Royal Blue & Gold"),
        ("Lucknowi Chikankari Embroidered Kurta Set", "Fabindia Kids", 2199, 3199, "Pure Cotton", "Mint Green"),
        ("Jacquard Sherwani Suit with Churidar", "Hopscotch Royal", 3499, 4999, "Silk Jacquard", "Maroon Gold"),
        ("Pathani Suit with Roll-Up Sleeves", "Biba Boys", 1699, 2399, "Linen Cotton", "Jet Black"),
        ("Zari Woven Bandhgala Indo-Western Suit", "DMSD Prince", 3299, 4699, "Raw Silk", "Wine Burgundy"),
        ("Bandhani Print Kurta with White Pajama", "Jaipur Kids", 1399, 1999, "Cotton Blend", "Mustard Yellow"),
        ("Embroidered Silk Waistcoat Kurta Set", "Kalaniketan Boys", 2699, 3800, "Art Silk", "Ivory Cream"),
        ("Khadi Cotton Handloom Short Kurta", "Khadi India", 999, 1499, "Handspun Khadi", "Saffron Orange"),
        ("Floral Print Festive Kurta with Dhoti", "Nino Bambino", 1599, 2299, "Organic Cotton", "Powder Blue"),
        ("Sequin Highlight Wedding Kurta Set", "DMSD Junior", 2499, 3500, "Silk Viscose", "Emerald Green"),
        ("Solid Band Collar Festive Kurta Pajama", "Peter England Kids", 1299, 1899, "Cotton Rich", "Ruby Red"),
        ("Dhoti Pants with Asymmetrical Kurta", "Little Muffet", 2199, 3100, "Cotton Silk", "Teal Navy"),
        ("Velvet Embroidered Waistcoat Kurta Set", "DMSD Bespoke", 2899, 4100, "Micro Velvet", "Royal Navy"),
        ("Hand Block Print Summer Kurta Set", "Anokhi Kids", 1399, 1999, "Mulmul Cotton", "Indigo White"),
        ("Raw Silk Traditional South Indian Pattu Set", "Chennai Silks", 2299, 3200, "Silk", "Cream & Gold"),
        ("Sherwani Style Long Coat with Dhoti", "Hopscotch Occasion", 3199, 4500, "Jacquard Silk", "Antique Bronze"),
        ("Mirror Work Festive Kurta Pajama", "DMSD Boys", 2399, 3400, "Georgette with Linings", "Sunshine Yellow"),
        ("Linen Blend Casual Festive Kurta", "Zara Kids", 1799, 2500, "Linen Cotton", "Sand Beige"),
        ("Embossed Self-Design Kurta with Churidar", "Manyavar Jr", 2799, 3999, "Silk Blend", "Lilac Mist"),
        ("Ikat Geometric Print Kurta Set", "Taavi Boys", 1499, 2100, "Ikat Cotton", "Cobalt Blue"),
        ("Bespoke Jodhpuri Suit for Boys", "DMSD Elite", 3899, 5500, "Poly Wool", "Charcoal Slate"),
        ("Chanderi Foil Print Kurta Pajama", "Libas Boys", 1699, 2400, "Chanderi Cotton", "Peach Orange"),
        ("Angrakha Style Overlap Kurta Set", "Mothercare", 1899, 2699, "Pure Cotton", "Olive Green"),
        ("Banarasi Border Silk Kurta with Stole", "Pothys Kids", 2599, 3700, "Art Silk", "Deep Maroon"),
    ]
    for n, b, p, op, f, c in boy_ethnic:
        kids_items.append({'name': n, 'brand': b, 'price': p, 'orig_price': op, 'fabric': f, 'colour': c, 'cat': cat_boys})

    # 25 Boys' Casual, Toddler & Baby Sets
    boy_casual = [
        ("Denim Dungaree Set with Striped T-Shirt", "GAP Kids", 1899, 2699, "Cotton Denim", "Indigo Blue"),
        ("3-Piece Formal Suit with Bow Tie & Suspenders", "Hopscotch Dapper", 2499, 3599, "Cotton Twill", "Navy Blue"),
        ("Organic Cotton Safari Print Romper Set", "Carter's", 999, 1499, "100% Organic Cotton", "Sage Safari"),
        ("Polo Collar T-Shirt with Chino Shorts", "U.S. Polo Jr", 1599, 2299, "Pique Cotton", "Red & Navy"),
        ("Casual Linen Summer Button Shirt & Shorts", "H&M Kids", 1699, 2399, "Linen Cotton", "Sand Khaki"),
        ("Cotton Dino Graphic Hooded Tracksuit", "Mothercare", 1799, 2599, "French Terry", "Olive Dino"),
        ("Camouflage Utility Cargo Joggers & Tee", "Zara Kids", 1499, 2199, "Cotton Ripstop", "Camo Green"),
        ("Snap Button Newborn Cotton Sleepsuit Pack", "Babyhug", 1099, 1599, "Combed Cotton", "Pastel Yellow"),
        ("Denim Jacket with Removable Fleece Hood", "Levi's Kids", 2299, 3299, "Cotton Denim", "Washed Blue"),
        ("Printed Cotton Pajama Set Pack of 3", "FirstCry", 899, 1299, "100% Cotton", "Multicolor Animal"),
        ("Colorblock Windbreaker Zip Jacket", "Nike Kids Style", 1999, 2800, "Water Resistant Poly", "Blue & White"),
        ("Cotton Overalls with Dinosaur Embroidery", "Gymboree", 1699, 2400, "Corduroy Cotton", "Caramel Tan"),
        ("Checked Flannel Shirt with Slim Jeans Set", "Wrangler Jr", 1899, 2699, "Cotton Flannel", "Red Check"),
        ("Soft Knit Cardigan Sweater Set", "Mini Klub", 1399, 1999, "Wool Blend Knit", "Heather Grey"),
        ("Waffle Knit Long Sleeve Tee & Pants", "Carter's", 1199, 1699, "Waffle Cotton", "Navy Blue"),
        ("Graphic Marvel Superhero T-Shirt", "DMSD Kids", 799, 1199, "100% Cotton", "Black Graphic"),
        ("Striped Breton Cotton T-Shirt & Chinos", "Marks & Spencer Kids", 1599, 2299, "Sustainable Cotton", "Navy Stripe"),
        ("Waterproof Winter Puffer Jacket", "Benetton Kids", 2799, 3999, "Quilted Poly", "Bright Red"),
        ("Cotton Muslin Jhabla & Nappy Set", "Taavi Baby", 699, 999, "Organic Muslin", "Unbleached Cotton"),
        ("Varsity Bomber Jacket for Boys", "H&M Trend", 1899, 2699, "Cotton Fleece", "Burgundy White"),
        ("Drawstring Cargo Shorts Pack of 2", "GAP Kids", 1299, 1800, "Cotton Twill", "Khaki & Olive"),
        ("Printed Swimwear Rashguard & Shorts", "Speedo Kids Style", 1499, 2100, "UPF 50+ Spandex", "Aqua Blue"),
        ("Festive Sherpa Fleece Lined Vest", "DMSD Junior", 1699, 2400, "Sherpa Fleece", "Camel Brown"),
        ("Dungaree Pinafore with Teddy Bear Pocket", "Hopscotch", 1499, 2100, "Soft Twill", "Denim Blue"),
        ("Casual Cotton Pullover Hoodie & Jogger", "Puma Kids Style", 1799, 2500, "Cotton Terry", "Charcoal Black"),
    ]
    for n, b, p, op, f, c in boy_casual:
        kids_items.append({'name': n, 'brand': b, 'price': p, 'orig_price': op, 'fabric': f, 'colour': c, 'cat': cat_baby})

    create_batch("Kids' Fashion", kids_items, cat_girls, KIDS_IMAGES)

    # 100 Accessories & Footwear items
    acc_items = []
    # 25 Handbags & Clutches
    handbag_names = [
        ("Zari Embroidered Raw Silk Bridal Potli Bag", "Sabyasachi Accessories", 2499, 3599, "Raw Silk with Zari", "Crimson Red & Gold"),
        ("Handcrafted Mother of Pearl Minaudiere Clutch", "DMSD Luxe", 3499, 4999, "Mother of Pearl Brass", "Iridescent White"),
        ("Full-Grain Genuine Leather Structured Tote", "Hidesign", 5999, 8500, "Full Grain Leather", "Tan Brown"),
        ("Kundan & Pearl Studded Box Evening Clutch", "Biba Accessories", 2899, 4199, "Velvet Kundan", "Antique Gold"),
        ("Vegan Leather Quilted Crossbody Chain Bag", "Da Milano Inspired", 2799, 3999, "Vegan Leather", "Midnight Black"),
        ("Handloom Banarasi Brocade Envelope Clutch", "Varanasi Crafts", 1899, 2699, "Banarasi Brocade", "Royal Magenta"),
        ("Bohemian Jute & Cotton Embroidered Tote", "Fabindia Heritage", 1499, 2199, "Jute & Cotton", "Multicolor Floral"),
        ("Embossed Croc-Effect Leather Shoulder Bag", "Zara Accessories", 2999, 4299, "Embossed Leather", "Emerald Green"),
        ("Velvet Dori Work Drawstring Batua", "Ritu Kumar Crafts", 2199, 3199, "Silk Velvet", "Deep Wine"),
        ("Woven Raffia Summer Straw Beach Bag", "Mango Accessories", 1999, 2800, "Natural Raffia", "Natural Sand"),
        ("Metallic Mesh Evening Wristlet Clutch", "DMSD Glam", 2299, 3299, "Metallic Mesh", "Rose Gold"),
        ("Kalamkari Handblock Print Fabric Satchel", "Taavi Crafts", 1699, 2400, "Kalamkari Cotton Leather", "Earth Indigo"),
        ("Geometric Acrylic Hard Shell Party Clutch", "DMSD Runway", 3199, 4500, "High-Gloss Acrylic", "Tortoiseshell"),
        ("Pebbled Leather Compact Camera Crossbody", "Fossil Inspired", 3899, 5500, "Pebbled Leather", "Burgundy Red"),
        ("Mirror Work Kutch Embroidered Sling Bag", "Kutch Artisans", 1299, 1899, "Cotton Mirror", "Multi Bright"),
        ("Structured Executive Laptop Work Bag", "Lavie Luxe", 3299, 4699, "PU Leather", "Navy Blue"),
        ("Satin Foldover Crystal Buckle Clutch", "DMSD Evening", 2699, 3800, "Duchess Satin", "Champagne Gold"),
        ("Macrame Hand-Knotted Bohemian Sling", "Fabindia Bohemian", 1399, 1999, "100% Organic Cotton", "Natural Beige"),
        ("Sequin Embroidered Cocktail Pouch Bag", "DMSD Couture", 1799, 2599, "Sequin Velvet", "Silver Shimmer"),
        ("Leather Flap Wallet with Gold Hardware", "Caprese", 1499, 2100, "Fine Faux Leather", "Blush Pink"),
        ("Handmade Brass Filigree Vintage Clutch", "Jaipur Royal", 4299, 6100, "Antiqued Brass", "Royal Gold"),
        ("Minimalist Slouchy Leather Hobo Bag", "Massimo Dutti Style", 4499, 6300, "Soft Suede Leather", "Olive Khaki"),
        ("Gota Patti Embellished Round Potli", "Biba Royal", 1999, 2800, "Silk Gota", "Mustard Yellow"),
        ("Convertible Backpack Leather Travel Handbag", "Baggit Exclusive", 2399, 3400, "Waterproof Faux Leather", "Charcoal Grey"),
        ("Crystal Encrusted Royal Minaudiere", "Judith Leiber Inspired", 5499, 7800, "Crystal Rhinestone Brass", "Prismatic Silver"),
    ]
    for n, b, p, op, f, c in handbag_names:
        acc_items.append({'name': n, 'brand': b, 'price': p, 'orig_price': op, 'fabric': f, 'colour': c, 'cat': cat_handbags})

    # 25 Footwear (Men & Women)
    footwear_names = [
        ("Handcrafted Zari Embroidered Leather Juttis", "Needledust Inspired", 2799, 3999, "Genuine Leather & Zari", "Antique Gold"),
        ("Kolhapuri Braided Leather Chappals", "Kolhapur Heritage", 1699, 2499, "Vegetable Tanned Leather", "Tan Brown"),
        ("Groom Velvet Zardozi Wedding Mojaris", "Manyavar Footwear", 3299, 4699, "Silk Velvet Leather", "Royal Maroon"),
        ("Crystal Embellished Block Heel Mules", "Metro Shoes", 2499, 3599, "Faux Leather Satin", "Rose Gold"),
        ("Italian Goodyear Welted Oxford Shoes", "Ruosh Luxe", 5999, 8500, "Full Grain Leather", "Dark Tan"),
        ("Mirror Work Ghungroo Festive Mojaris", "Jaipur Crafts", 1899, 2699, "Embroidered Silk", "Rani Pink"),
        ("Classic Penny Loafers in Polished Leather", "Bata Red Label", 2899, 4100, "Polished Leather", "Midnight Black"),
        ("Strappy Stiletto Evening Party Sandals", "Catwalk Luxe", 2299, 3299, "Metallic Synthetic", "Champagne Gold"),
        ("Handwoven Tussar Fabric Ethnic Slip-ons", "Fabindia Footwear", 1799, 2500, "Tussar Silk Rubber", "Mustard Tan"),
        ("Formal Monk Strap Leather Brogues", "Hush Puppies", 4499, 6300, "Genuine Burnished Leather", "Cognac Brown"),
        ("Pointed Toe Kitten Heel Court Shoes", "Mochi Footwear", 2199, 3100, "Patent Faux Leather", "Classic Nude"),
        ("Brogue Detail Wingtip Chelsea Boots", "Woodland Premium", 4999, 7100, "Nubuck Leather", "Rustic Brown"),
        ("Pearl Beaded Bridal Stiletto Pumps", "DMSD Haute", 3699, 5200, "Satin Pearls", "Pristine White"),
        ("Braided Strap Flat Slide Sandals", "Inc.5", 1499, 2100, "Cushioned Leatherette", "Bronze Gold"),
        ("Suede Tassel Loafers for Men", "Zara Man Footwear", 3499, 4999, "Genuine Suede", "Navy Blue"),
        ("Gota Patti Embroidered Wedges", "Rocia by Mochi", 2399, 3400, "Silk Gota Crepe", "Maroon Gold"),
        ("Leather Peshawari Chappals with Cushioned Sole", "Khadim's Heritage", 1599, 2299, "Soft Leather", "Jet Black"),
        ("Velvet Ankle Strap D'Orsay Party Heels", "Aldo Style", 3199, 4500, "Micro Velvet", "Emerald Green"),
        ("Casual White Leather Minimalist Sneakers", "Stan Smith Inspired", 2799, 3999, "Nappa Faux Leather", "Clean White"),
        ("Bespoke Hand-painted Leather Mojaris", "DMSD Royal", 2999, 4200, "Camel Leather", "Indigo Blue"),
        ("Criss-Cross Leather Roman Gladiator Flats", "DMSD Studio", 1699, 2400, "Genuine Leather", "Caramel Brown"),
        ("Derby Formal Lace-up Business Shoes", "Red Tape Executive", 2299, 3299, "Burnished Leather", "Oxford Brown"),
        ("Sequinned Peep-Toe Platform Heels", "DMSD Glam", 2899, 4100, "Sequin Poly", "Silver Metallic"),
        ("Handloom Ikat Fabric Casual Espadrilles", "Taavi Footwear", 1399, 1999, "Ikat Cotton Jute", "Red Navy"),
        ("Traditional Rajasthani Khussa Shoes", "Jodhpur Artisan", 1799, 2599, "Embroidered Leather", "Mustard Green"),
    ]
    for n, b, p, op, f, c in footwear_names:
        acc_items.append({'name': n, 'brand': b, 'price': p, 'orig_price': op, 'fabric': f, 'colour': c, 'cat': cat_footwear})

    # 25 Dupattas & Shawls
    shawl_names = [
        ("Banarasi Katan Silk Zari Brocade Dupatta", "Varanasi Weaves", 3299, 4699, "Katan Silk", "Ruby Red with Gold Zari"),
        ("Pure Kashmiri Pashmina Hand-Embroidered Shawl", "Kashmir Loom", 8999, 12999, "100% Cashmere Pashmina", "Natural Cream"),
        ("Phulkari Heavy Hand-Embroidered Chiffon Odhani", "Amritsar Crafts", 2199, 3199, "Pure Chiffon", "Multicolor Brights"),
        ("Bandhani Silk Heavy Zari Border Dupatta", "Kutch Heritage", 2499, 3599, "Georgette Silk", "Sindoor Red & Yellow"),
        ("Chanderi Silk Tissue Zari Dupatta", "Chanderi Weavers", 1899, 2699, "Chanderi Silk Tissue", "Liquid Gold"),
        ("Kalamkari Hand-Painted Cotton Dupatta", "Srikalahasti Crafts", 1699, 2399, "Organic Cotton", "Indigo & Ochre"),
        ("Organza Scallop Floral Embroidered Dupatta", "DMSD Couture", 2799, 3999, "Silk Organza", "Dusty Pink"),
        ("Tussar Silk Hand Block Print Stole", "Bishnupur Looms", 1999, 2800, "Tussar Silk", "Mustard Khaki"),
        ("Kani Weave Floral Kashmiri Woollen Shawl", "Shawls of Kashmir", 4999, 7100, "Merino Wool", "Midnight Navy Floral"),
        ("Gota Patti Handwork Net Bridal Veil", "Jaipur Royal", 2999, 4200, "Soft French Net", "Scarlet Maroon"),
        ("Patola Silk Geometric Motif Dupatta", "Patan Silks", 4299, 6100, "Patola Silk", "Royal Green & Red"),
        ("Pure Linen Handwoven Silver Zari Stole", "Linen Club", 1499, 2199, "100% Linen", "Silver Grey"),
        ("Chikankari Shadow Work Georgette Dupatta", "Ada Chikan", 2399, 3400, "Viscose Georgette", "Powder Blue"),
        ("Silk Brocade Regal Sherwani Stole for Men", "Manyavar Groom", 2699, 3800, "Banarasi Brocade", "Ivory Gold"),
        ("Ajrakh Natural Dye Modal Silk Dupatta", "Kutch Artisans", 2199, 3100, "Modal Silk", "Madder Indigo"),
        ("Pochampally Ikat Silk Contrast Dupatta", "Telangana Handloom", 2599, 3700, "Ikat Silk", "Teal Orange"),
        ("Velvet Embroidered Winter Bridal Shawl", "Sabyasachi Style", 5499, 7800, "Micro Velvet", "Royal Wine"),
        ("Maheshwari Silk Cotton Reversible Dupatta", "Maheshwar Craft", 1799, 2500, "Silk Cotton", "Rosewood Maroon"),
        ("Sequin Bordered Heavy Georgette Dupatta", "DMSD Festive", 2299, 3299, "Poly Georgette", "Champagne Beige"),
        ("Tussar Ghicha Textured Handloom Shawl", "Jharkhand Silk", 2899, 4100, "Ghicha Tussar", "Natural Earth"),
        ("Brocade Floral Border Tissue Dupatta", "Biba Royal", 1999, 2800, "Tissue Poly", "Emerald Gold"),
        ("Mirror Work Bandhani Heavy Bridal Chunni", "Rajasthan Looms", 3199, 4500, "Georgette Bandhani", "Hot Pink"),
        ("Kashmiri Aari Work Warm Stole", "Kashmir Artisans", 1699, 2400, "Soft Wool Blend", "Charcoal Multi"),
        ("Cutwork Organza Pearl Embellished Dupatta", "DMSD Atelier", 3499, 4999, "Organza Silk", "Ivory White"),
        ("Hand-Knitted Pure Angora Winter Scarf", "Himachal Weavers", 2299, 3200, "Angora Wool", "Soft Lilac"),
    ]
    for n, b, p, op, f, c in shawl_names:
        acc_items.append({'name': n, 'brand': b, 'price': p, 'orig_price': op, 'fabric': f, 'colour': c, 'cat': cat_acc})

    # 25 Jewellery & Fashion Accents
    jewellery_names = [
        ("Temple Jewellery 22K Gold Plated Choker Set", "Tanishq Inspired", 4499, 6499, "Brass with 22K Gold Micro-Plating", "Temple Gold"),
        ("Kundan Polki Bridal Necklace with Earrings", "Sabyasachi Jewelry", 6999, 9899, "Kundan Meenakari", "Ivory Emerald"),
        ("Antique Matte Gold Coin Laxmi Haar", "Kalyan Heritage", 3899, 5500, "Copper Alloy Matte Gold", "Matte Antique Gold"),
        ("Meenakari Hand-Painted Peacock Jhumkas", "Jaipur Royal Jewels", 1299, 1899, "Meenakari Enamel", "Rani Pink Green"),
        ("Freshwater Cultured Pearl 3-Layer Mala", "Mangatrai Pearls", 2999, 4299, "Genuine Freshwater Pearls", "Lustrous White"),
        ("Oxidised Silver Bohemian Statement Necklace", "Tribe Amrapali", 1799, 2599, "German Silver", "Oxidised Antique"),
        ("Rose Gold Chronograph Crystal Bezel Watch", "Titan Raga Inspired", 4999, 7100, "Stainless Steel Ion Plating", "Rose Gold"),
        ("Emerald Green Zirconia Choker Set", "Suhani Pittie Style", 3499, 4999, "Cubic Zirconia Brass", "Emerald Green"),
        ("Guttapusalu Pearl Cluster Traditional Haar", "South Indian Jewels", 5199, 7400, "Gold Plated Pearls", "Heritage Gold"),
        ("Men's Reversible Genuine Leather Belt with Automatic Buckle", "Tommy Hilfiger Style", 1899, 2699, "Full Grain Leather", "Black & Brown"),
        ("Zardozi Hand Embroidered Mens Safa Kalgi", "Manyavar Accessories", 1499, 2199, "Gold Plated Brass Rhinestone", "Ruby Gold"),
        ("Cubic Zirconia Solitaire Pendant with Chain", "Giva Inspired", 1699, 2400, "925 Sterling Silver", "Diamond Silver"),
        ("Chikankari Hand Embroidered Hair Band", "DMSD Accessories", 699, 999, "Mulmul Cotton", "Pastel Peach"),
        ("Heavy Filigree Rajputi Aad Necklace Set", "Jodhpur Heritage", 4799, 6800, "Gold Plated Brass", "Rajputi Gold"),
        ("Silk Brocade Pocket Square & Cufflink Box Set", "Raymond Fine Accents", 1599, 2299, "Pure Silk Brocade", "Wine Gold"),
        ("Handmade Brass Temple Kada Bangles (Pair)", "Amrapali Classic", 2199, 3100, "Brass Metalwork", "Antique Gold"),
        ("Chandelier Crystal Drops Party Earrings", "Swarovski Inspired", 1999, 2800, "Austrian Crystal", "Prismatic Clear"),
        ("Men's Onyx Stone Signet Ring in Sterling Silver", "DMSD Men", 1899, 2700, "925 Silver Natural Onyx", "Silver & Black"),
        ("Gold-Toned Multi-Layered Waist Belt (Kamarbandh)", "Biba Jewels", 1799, 2500, "Gold Plated Alloy", "Imperial Gold"),
        ("Hand-Carved Wooden Jewelry Box with Brass Inlay", "Saharanpur Crafts", 1299, 1899, "Sheesham Wood Brass", "Natural Teak"),
        ("Floral Gota Jewellery Set for Haldi (Necklace, Maangtikka, Earrings)", "Floral Craft", 999, 1499, "Fabric Gota Pearls", "Yellow & White"),
        ("Classic Aviator Polarised UV400 Sunglasses", "Ray-Ban Inspired", 2499, 3500, "Alloy Frame Polarised Glass", "Gold Green"),
        ("Leather Bi-Fold Wallet & Keyring Gift Combo", "Wildhorn Luxe", 1399, 1999, "Genuine Leather", "Cocoa Brown"),
        ("Hand-woven Pure Pashmina Muffler for Men", "Kashmir Weaves", 2799, 3999, "Pure Pashmina", "Charcoal Melange"),
        ("Polki Maang Tikka with Matching Passa", "DMSD Royal Accents", 1899, 2700, "Polki Kundan Pearls", "Kundan Gold"),
    ]
    for n, b, p, op, f, c in jewellery_names:
        acc_items.append({'name': n, 'brand': b, 'price': p, 'orig_price': op, 'fabric': f, 'colour': c, 'cat': cat_acc})

    create_batch("Accessories & Footwear", acc_items, cat_handbags, ACC_IMAGES)

    print("=" * 70)
    print("FINISHED SEEDING 400 NON-REPEATING REALISTIC PRODUCTS!")
    print(f"Total Products in Database now: {Product.objects.count()}")
    print("=" * 70)

if __name__ == '__main__':
    run_seed()
