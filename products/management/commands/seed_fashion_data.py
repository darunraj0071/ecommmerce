import requests
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from accounts.models import User, SellerProfile
from categories.models import Category
from products.models import Product, ProductImage, ProductVariant
from inventory.models import InventoryHistory

class Command(BaseCommand):
    help = "Seed categories, sellers, and fashion apparel using Free Fashion APIs and curated apparel data"

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE("Initializing DMSD Fashion Catalog..."))

        # 1. CREATE CATEGORIES & SUBCATEGORIES
        cat_structure = {
            "Women's Fashion": {
                "description": "Ethnic sarees, handcrafted kurtis, evening dresses, and western wear",
                "subs": ["Sarees", "Kurtis", "Dresses", "Tops", "Jeans", "Traditional Wear", "Western Wear"]
            },
            "Men's Fashion": {
                "description": "Tailored shirts, casual tees, trousers, blazers, and traditional kurtas",
                "subs": ["Shirts", "T-Shirts", "Jeans", "Trousers", "Jackets", "Traditional Wear"]
            },
            "Kids' Fashion": {
                "description": "Comfortable, premium clothing for boys, girls, and infants",
                "subs": ["Boys Clothing", "Girls Clothing", "Baby Clothing"]
            },
            "Footwear & Accessories": {
                "description": "Designer leather shoes, stilettos, handbags, and fashion accents",
                "subs": ["Footwear", "Fashion Accessories"]
            }
        }

        created_categories = {}
        for main_name, data in cat_structure.items():
            parent_cat, _ = Category.objects.get_or_create(
                name=main_name,
                defaults={
                    'slug': slugify(main_name),
                    'description': data['description'],
                    'is_active': True
                }
            )
            created_categories[main_name] = parent_cat
            for sub_name in data['subs']:
                sub_cat, _ = Category.objects.get_or_create(
                    name=sub_name,
                    parent=parent_cat,
                    defaults={
                        'slug': slugify(f"{main_name}-{sub_name}"),
                        'description': f"Premium {sub_name} collection",
                        'is_active': True
                    }
                )
                created_categories[sub_name] = sub_cat

        self.stdout.write(self.style.SUCCESS(f"Categories seeded: {Category.objects.count()} categories & subcategories."))

        # 2. CREATE VERIFIED SELLERS
        seller1_user, _ = User.objects.get_or_create(
            username='meera_silks',
            defaults={
                'email': 'contact@meerasilks.com',
                'first_name': 'Meera',
                'last_name': 'Sundaram',
                'role': 'seller',
                'phone_number': '9840123456'
            }
        )
        seller1_user.set_password('SellerPassword@123')
        seller1_user.save()
        SellerProfile.objects.get_or_create(
            user=seller1_user,
            defaults={
                'business_name': 'Meera Heritage Silks & Sarees',
                'business_address': '42 Weaver Street, Gandhi Road, Kanchipuram, Tamil Nadu 631501',
                'gst_or_tax_id': 'GSTIN33AABCM9124K1Z0',
                'business_phone': '9840123456',
                'is_approved': True
            }
        )

        seller2_user, _ = User.objects.get_or_create(
            username='royal_loom',
            defaults={
                'email': 'hello@royalloom.com',
                'first_name': 'Vikram',
                'last_name': 'Singhania',
                'role': 'seller',
                'phone_number': '9811234567'
            }
        )
        seller2_user.set_password('SellerPassword@123')
        seller2_user.save()
        SellerProfile.objects.get_or_create(
            user=seller2_user,
            defaults={
                'business_name': 'Royal Loom Contemporary Atelier',
                'business_address': 'Plot 15, Fashion Design Enclave, Shahpur Jat, New Delhi 110049',
                'gst_or_tax_id': 'GSTIN07AAACR4512P1ZN',
                'business_phone': '9811234567',
                'is_approved': True
            }
        )

        # 3. SEED CURATED HIGH-ACCURACY FASHION PRODUCTS
        curated_products = [
            # Sarees & Ethnic
            {
                'seller': seller1_user,
                'category': created_categories.get('Sarees') or created_categories["Women's Fashion"],
                'name': 'Kanchipuram Pure Zari Silk Saree - Royal Crimson',
                'brand': 'Meera Heritage Silks',
                'description': 'Handwoven pure mulberry silk saree adorned with authentic gold zari floral jaal and contrasting peacock pallu. Accompanied by unstitched matching blouse piece.',
                'price': 4999.00,
                'original_price': 8999.00,
                'stock': 12,
                'fabric': '100% Pure Mulberry Silk',
                'colour': 'Crimson Red',
                'pattern': 'Zari Woven Floral Brocade',
                'fit_type': 'Traditional Draped',
                'length': '6.3 Meters with Blouse Piece',
                'occasion': 'Wedding / Festive Ceremonies',
                'care_instructions': 'Strictly Dry Clean Only',
                'images': [
                    'https://images.unsplash.com/photo-1610030469983-98e550d6193c?auto=format&fit=crop&w=800&q=80',
                    'https://images.unsplash.com/photo-1617627143750-d86bc21e42bb?auto=format&fit=crop&w=800&q=80',
                ]
            },
            {
                'seller': seller1_user,
                'category': created_categories.get('Kurtis') or created_categories["Women's Fashion"],
                'name': 'Chanderi Hand-Embroidered Anarkali Kurti',
                'brand': 'Meera Heritage Silks',
                'description': 'Artisanal Chanderi cotton-silk Anarkali silhouette featuring delicate Gota Patti borders and hand-embroidered sequin yoke. Soft mulmul inner lining for breathable luxury.',
                'price': 2299.00,
                'original_price': 3999.00,
                'stock': 18,
                'fabric': 'Chanderi Cotton Silk with Mulmul Lining',
                'colour': 'Emerald Green',
                'pattern': 'Gota Patti & Foil Print',
                'fit_type': 'Flared Anarkali Fit',
                'sleeve_type': '3/4th Sleeve',
                'neck_type': 'Sweetheart Neck',
                'length': 'Calf Length (48 inches)',
                'occasion': 'Festive / Haldi / Sangeet',
                'care_instructions': 'Dry Clean Preferred or Gentle Hand Wash',
                'images': [
                    'https://images.unsplash.com/photo-1583391733956-3750e0ff4e8b?auto=format&fit=crop&w=800&q=80',
                    'https://images.unsplash.com/photo-1594938298603-c8148c4dae35?auto=format&fit=crop&w=800&q=80',
                ]
            },
            {
                'seller': seller2_user,
                'category': created_categories.get('Dresses') or created_categories["Women's Fashion"],
                'name': 'Pleated Satin Midi Slip Dress',
                'brand': 'Royal Loom Atelier',
                'description': 'Lustrous champagne-toned satin slip dress featuring fine accordion pleats, adjustable crossover spaghetti straps, and side slit. Drapes gracefully for evening cocktails.',
                'price': 2850.00,
                'original_price': 4500.00,
                'stock': 15,
                'fabric': 'High-Density Crepe Satin',
                'colour': 'Champagne Gold',
                'pattern': 'Solid Pleated',
                'fit_type': 'Slim Flattering Silhouette',
                'sleeve_type': 'Sleeveless / Adjustable Straps',
                'neck_type': 'Cowl Neck',
                'length': 'Midi Length (44 inches)',
                'occasion': 'Cocktail Parties / Date Night',
                'care_instructions': 'Cold Machine Wash on Delicate Cycle',
                'images': [
                    'https://images.unsplash.com/photo-1595777457583-95e059d581b8?auto=format&fit=crop&w=800&q=80',
                    'https://images.unsplash.com/photo-1572804013309-59a88b7e92f1?auto=format&fit=crop&w=800&q=80',
                ]
            },
            {
                'seller': seller2_user,
                'category': created_categories.get('Shirts') or created_categories["Men's Fashion"],
                'name': 'Premium Egyptian Giza Cotton Formal Shirt',
                'brand': 'Royal Loom Atelier',
                'description': 'Masterfully crafted from 100% long-staple Egyptian Giza cotton with wrinkle-resistant finish, reinforced mother-of-pearl buttons, and French seams.',
                'price': 1899.00,
                'original_price': 3299.00,
                'stock': 24,
                'fabric': '100% Egyptian Giza Cotton (Super 120s)',
                'colour': 'Classic Crisp White',
                'pattern': 'Subtle Twill Weave',
                'fit_type': 'Tailored Slim Fit',
                'sleeve_type': 'Full Sleeve with Dual Button Cuffs',
                'neck_type': 'Semi-Spread Formal Collar',
                'length': 'Standard Tuck-in Length',
                'occasion': 'Corporate / Formal Events',
                'care_instructions': 'Machine wash warm, warm iron while damp',
                'images': [
                    'https://images.unsplash.com/photo-1602810318383-e386cc2a3ccf?auto=format&fit=crop&w=800&q=80',
                    'https://images.unsplash.com/photo-1596755094514-f87e34085b2c?auto=format&fit=crop&w=800&q=80',
                ]
            },
            {
                'seller': seller2_user,
                'category': created_categories.get('Jackets') or created_categories["Men's Fashion"],
                'name': 'Tailored Italian Wool Blend Blazer',
                'brand': 'Royal Loom Atelier',
                'description': 'Single-breasted 2-button blazer tailored from fine wool-linen blend with peak lapels, double back vents, and custom jacquard inner lining.',
                'price': 5499.00,
                'original_price': 9999.00,
                'stock': 8,
                'fabric': 'Wool & Linen Breathable Blend',
                'colour': 'Midnight Navy',
                'pattern': 'Textured Micro-Houndstooth',
                'fit_type': 'Modern Structured Fit',
                'sleeve_type': 'Long Sleeve with Functional Cuff Buttons',
                'neck_type': 'Peak Lapel',
                'occasion': 'Formal / Business Networking',
                'care_instructions': 'Professional Dry Clean Only',
                'images': [
                    'https://images.unsplash.com/photo-1507679799987-c73779587ccf?auto=format&fit=crop&w=800&q=80',
                    'https://images.unsplash.com/photo-1594938298603-c8148c4dae35?auto=format&fit=crop&w=800&q=80',
                ]
            },
            {
                'seller': seller1_user,
                'category': created_categories.get('Traditional Wear') or created_categories["Men's Fashion"],
                'name': 'Raw Silk Embroidered Kurta Pajama Set',
                'brand': 'Meera Heritage Silks',
                'description': 'Regal raw silk men’s kurta featuring intricate thread embroidery around mandarin collar and placket. Paired with comfortable cotton-silk churidar pants.',
                'price': 3499.00,
                'original_price': 5999.00,
                'stock': 14,
                'fabric': 'Art Raw Silk with Cotton Churidar',
                'colour': 'Mustard Gold / Ivory',
                'pattern': 'Thread Zari Embroidered Neckline',
                'fit_type': 'Straight Comfort Fit',
                'sleeve_type': 'Full Sleeve',
                'neck_type': 'Mandarin Collar',
                'length': 'Knee Length',
                'occasion': 'Wedding Sangeet / Diwali / Eid',
                'care_instructions': 'Dry Clean Only',
                'images': [
                    'https://images.unsplash.com/photo-1597983073493-88cd35cf93b0?auto=format&fit=crop&w=800&q=80',
                    'https://images.unsplash.com/photo-1617137984095-74e4e5e3613f?auto=format&fit=crop&w=800&q=80',
                ]
            },
            {
                'seller': seller2_user,
                'category': created_categories.get('Footwear') or created_categories["Footwear & Accessories"],
                'name': 'Handcrafted Full-Grain Leather Chelsea Boots',
                'brand': 'Royal Loom Atelier',
                'description': 'Hand-burnished full-grain crust leather with flexible Goodyear-welted rubber outsole, memory foam cushioning, and elasticized side gussets.',
                'price': 4200.00,
                'original_price': 6999.00,
                'stock': 10,
                'fabric': 'Full-Grain Italian Calf Leather',
                'colour': 'Burnished Tan Brown',
                'pattern': 'Solid Smooth Leather',
                'fit_type': 'Comfort Ergonomic Fit',
                'occasion': 'Smart Casual / Travel',
                'care_instructions': 'Condition with neutral leather wax polish',
                'images': [
                    'https://images.unsplash.com/photo-1549298916-b41d501d3772?auto=format&fit=crop&w=800&q=80',
                    'https://images.unsplash.com/photo-1525966222134-fcfa99b8ae77?auto=format&fit=crop&w=800&q=80',
                ]
            },
            {
                'seller': seller2_user,
                'category': created_categories.get('Fashion Accessories') or created_categories["Footwear & Accessories"],
                'name': 'Structured Saffiano Leather Tote Bag',
                'brand': 'Royal Loom Atelier',
                'description': 'Architectural structured tote bag crafted from scratch-resistant Saffiano leather with gold-tone hardware, zippered central laptop compartment, and protective metal feet.',
                'price': 3199.00,
                'original_price': 5299.00,
                'stock': 7,
                'fabric': 'Cross-Grain Saffiano Leather',
                'colour': 'Classic Black & Gold',
                'pattern': 'Cross-Hatch Texture',
                'occasion': 'Workplace / Everyday Luxury',
                'care_instructions': 'Wipe clean with a damp microfiber cloth',
                'images': [
                    'https://images.unsplash.com/photo-1584917865442-de89df76afd3?auto=format&fit=crop&w=800&q=80',
                    'https://images.unsplash.com/photo-1548036328-c9fa89d128fa?auto=format&fit=crop&w=800&q=80',
                ]
            }
        ]

        # Insert Curated Apparel Products
        for p_data in curated_products:
            prod, created = Product.objects.get_or_create(
                name=p_data['name'],
                seller=p_data['seller'],
                defaults={
                    'category': p_data['category'],
                    'brand': p_data['brand'],
                    'description': p_data['description'],
                    'price': p_data['price'],
                    'original_price': p_data['original_price'],
                    'stock': p_data['stock'],
                    'fabric': p_data.get('fabric'),
                    'colour': p_data.get('colour'),
                    'pattern': p_data.get('pattern'),
                    'fit_type': p_data.get('fit_type'),
                    'sleeve_type': p_data.get('sleeve_type'),
                    'neck_type': p_data.get('neck_type'),
                    'length': p_data.get('length'),
                    'occasion': p_data.get('occasion'),
                    'care_instructions': p_data.get('care_instructions'),
                    'is_approved': True,
                    'is_active': True,
                    'is_featured': True
                }
            )

            if created:
                for idx, img_url in enumerate(p_data['images']):
                    ProductImage.objects.create(
                        product=prod,
                        image_url=img_url,
                        view_type='front' if idx == 0 else 'detail',
                        is_primary=(idx == 0)
                    )

                sizes = ['S', 'M', 'L', 'XL'] if 'Saree' not in prod.name and 'Bag' not in prod.name and 'Boots' not in prod.name else (['Free Size'] if 'Boots' not in prod.name else ['UK 7', 'UK 8', 'UK 9', 'UK 10'])
                for s in sizes:
                    ProductVariant.objects.create(
                        product=prod,
                        size=s,
                        colour_name=prod.colour or 'Standard',
                        stock=max(2, prod.stock // len(sizes))
                    )

                InventoryHistory.objects.create(
                    product=prod,
                    quantity_changed=prod.stock,
                    balance_after=prod.stock,
                    change_type='RESTOCK',
                    notes="Curated catalog initialization"
                )

        # 4. FETCH FREE FASHION API PRODUCTS (DummyJSON & FakeStore)
        self.stdout.write("Fetching items from Free Products API...")
        try:
            # DummyJSON women's dresses
            resp = requests.get('https://dummyjson.com/products/category/womens-dresses', timeout=6)
            if resp.status_code == 200:
                dresses = resp.json().get('products', [])[:4]
                for item in dresses:
                    prod_name = item.get('title')
                    if not Product.objects.filter(name=prod_name).exists():
                        price_in_inr = round(float(item.get('price', 40)) * 80, 2)
                        orig_price_inr = round(price_in_inr * 1.35, 2)
                        p = Product.objects.create(
                            seller=seller2_user,
                            category=created_categories.get('Dresses') or created_categories["Women's Fashion"],
                            name=prod_name,
                            brand=item.get('brand') or 'DMSD Boutique',
                            description=item.get('description'),
                            price=price_in_inr,
                            original_price=orig_price_inr,
                            stock=item.get('stock', 15),
                            fabric='Soft Rayon & Chiffon Blend',
                            colour='Pastel Patterned',
                            fit_type='Regular Flare Fit',
                            occasion='Casual / Weekend Outing',
                            care_instructions='Machine wash cold with like colors',
                            is_approved=True,
                            is_active=True
                        )
                        images = item.get('images', [item.get('thumbnail')])
                        for idx, url in enumerate(images[:3]):
                            ProductImage.objects.create(
                                product=p,
                                image_url=url,
                                view_type='front' if idx == 0 else 'detail',
                                is_primary=(idx == 0)
                            )
                        for sz in ['S', 'M', 'L', 'XL']:
                            ProductVariant.objects.create(
                                product=p,
                                size=sz,
                                colour_name='Patterned',
                                stock=max(2, p.stock // 4)
                            )
                        InventoryHistory.objects.create(
                            product=p,
                            quantity_changed=p.stock,
                            balance_after=p.stock,
                            change_type='RESTOCK',
                            notes="Imported via Free Products API"
                        )
        except Exception as e:
            self.stdout.write(self.style.WARNING(f"API Fetch notice: {e}"))

        total_prods = Product.objects.count()
        self.stdout.write(self.style.SUCCESS(f"Successfully seeded database! Total products now: {total_prods}"))
