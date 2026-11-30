from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse

from .models import Product, ProductImage, ProductVariant
from .forms import ProductForm, ProductImageForm, ProductVariantForm
from categories.models import Category
from accounts.decorators import seller_required, seller_approved_required
from inventory.models import InventoryHistory

def product_list_view(request):
    """
    Public and Buyer browsing catalog with search, multi-facet filtering, and sorting.
    """
    products = Product.objects.filter(is_active=True, is_approved=True).select_related('category', 'seller').prefetch_related('images')

    # Query parameters
    search_query = request.GET.get('q', '').strip()
    category_slug = request.GET.get('category', '').strip()
    brand_filter = request.GET.get('brand', '').strip()
    sort_by = request.GET.get('sort', 'newest')
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')

    # Search
    if search_query:
        # Save to recent searches (up to 8 unique terms)
        recent = request.session.get('recent_searches', [])
        if search_query in recent:
            recent.remove(search_query)
        recent.insert(0, search_query)
        request.session['recent_searches'] = recent[:8]
        request.session.modified = True

        products = products.filter(
            Q(name__icontains=search_query) |
            Q(brand__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(category__name__icontains=search_query) |
            Q(fabric__icontains=search_query)
        )

    # Category filter
    selected_category = None
    if category_slug:
        CATEGORY_ALIAS_MAP = {
            'women': 'womens-fashion',
            'men': 'mens-fashion',
            'kids': 'kids-fashion',
            'accessories': 'footwear-accessories',
            'footwear': 'footwear-accessories',
        }
        resolved_slug = CATEGORY_ALIAS_MAP.get(category_slug.lower(), category_slug)
        selected_category = Category.objects.filter(slug=resolved_slug).first()
        if not selected_category:
            selected_category = Category.objects.filter(slug__icontains=category_slug).first()
        if selected_category:
            # Include all child categories as well as the category itself
            child_ids = list(selected_category.subcategories.values_list('id', flat=True)) + [selected_category.id]
            products = products.filter(category_id__in=child_ids)

    # Brand filter
    if brand_filter:
        products = products.filter(brand__iexact=brand_filter)

    # Price range
    if min_price:
        try:
            products = products.filter(price__gte=float(min_price))
        except ValueError:
            pass
    if max_price:
        try:
            products = products.filter(price__lte=float(max_price))
        except ValueError:
            pass

    # Sorting
    if sort_by == 'price_asc':
        products = products.order_by('price')
    elif sort_by == 'price_desc':
        products = products.order_by('-price')
    elif sort_by == 'featured':
        products = products.order_by('-is_featured', '-created_at')
    else:  # newest
        products = products.order_by('-created_at')

    # Unique brands for filter sidebar
    available_brands = Product.objects.filter(is_active=True, is_approved=True).values_list('brand', flat=True).distinct()[:15]
    all_categories = Category.objects.filter(parent=None, is_active=True).prefetch_related('subcategories')

    # Pagination
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'products': page_obj,
        'search_query': search_query,
        'selected_category': selected_category,
        'available_brands': available_brands,
        'all_categories': all_categories,
        'sort_by': sort_by,
        'total_count': products.count(),
        'min_price': min_price or '',
        'max_price': max_price or '',
        'recent_searches': request.session.get('recent_searches', []),
    }
    return render(request, 'products/product_list.html', context)


def clear_recent_searches_view(request):
    """
    Clears the recent searches stored in session for the buyer.
    """
    if 'recent_searches' in request.session:
        request.session['recent_searches'] = []
        request.session.modified = True
    messages.info(request, "Search history cleared.")
    referer = request.META.get('HTTP_REFERER')
    if referer:
        return redirect(referer)
    return redirect('products:list')


def product_detail_view(request, pk):
    """
    Dedicated Product Details Page with specifications, multiple images, and variant selection.
    """
    product = get_object_or_404(
        Product.objects.select_related('category', 'seller', 'seller__seller_profile').prefetch_related('images', 'variants', 'reviews'),
        pk=pk
    )

    # Related products from same category
    related_products = Product.objects.filter(
        category=product.category,
        is_active=True,
        is_approved=True
    ).exclude(pk=product.pk)[:4]

    # Available sizes
    variants = product.variants.all()
    available_sizes = [v.size for v in variants if v.stock > 0]
    if not available_sizes:
        available_sizes = ['S', 'M', 'L', 'XL']

    context = {
        'product': product,
        'related_products': related_products,
        'variants': variants,
        'available_sizes': available_sizes,
    }
    return render(request, 'products/product_detail.html', context)


@seller_approved_required
def product_create_view(request):
    """
    Seller endpoint to upload new clothing products with multiple images and variants.
    """
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            product = form.save(commit=False)
            product.seller = request.user
            product.is_approved = True  # Verified sellers auto-list or admin can moderate
            product.save()

            # Handle primary image and multiple image uploads
            images = request.FILES.getlist('images')
            for index, img_file in enumerate(images):
                ProductImage.objects.create(
                    product=product,
                    image=img_file,
                    view_type='front' if index == 0 else 'detail',
                    is_primary=(index == 0)
                )

            # Create default size variants (S, M, L, XL)
            default_sizes = request.POST.getlist('sizes')
            if not default_sizes:
                default_sizes = ['S', 'M', 'L', 'XL']
            
            per_size_stock = max(1, product.stock // len(default_sizes))
            for sz in default_sizes:
                ProductVariant.objects.create(
                    product=product,
                    size=sz,
                    colour_name=product.colour or 'Standard',
                    stock=per_size_stock
                )

            # Record initial inventory history log
            InventoryHistory.objects.create(
                product=product,
                quantity_changed=product.stock,
                balance_after=product.stock,
                change_type='RESTOCK',
                notes="Initial product stock upload"
            )

            if request.user.is_platform_admin:
                messages.success(request, f"Admin created product '{product.name}' and published to the platform catalog.")
                return redirect('dashboard:admin_hub')
            else:
                messages.success(request, f"Product '{product.name}' created and added to your boutique catalog.")
                return redirect('dashboard:seller_products')
    else:
        form = ProductForm()

    return render(request, 'seller/product_form.html', {'form': form, 'title': 'Add New Fashion Product'})


@seller_required
def product_edit_view(request, pk):
    """
    Seller endpoint to modify product information and upload additional gallery photos.
    """
    product = get_object_or_404(Product, pk=pk, seller=request.user)
    old_stock = product.stock

    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            updated_product = form.save()

            # Handle additional gallery images
            new_images = request.FILES.getlist('images')
            for img_file in new_images:
                ProductImage.objects.create(
                    product=updated_product,
                    image=img_file,
                    view_type='detail',
                    is_primary=False
                )

            # Check stock change for inventory history tracking
            if updated_product.stock != old_stock:
                diff = updated_product.stock - old_stock
                InventoryHistory.objects.create(
                    product=updated_product,
                    quantity_changed=diff,
                    balance_after=updated_product.stock,
                    change_type='ADJUSTMENT' if diff < 0 else 'RESTOCK',
                    notes=f"Stock updated from {old_stock} to {updated_product.stock}"
                )

            messages.success(request, f"Product '{updated_product.name}' details updated.")
            return redirect('dashboard:seller_products')
    else:
        form = ProductForm(instance=product)

    return render(request, 'seller/product_form.html', {
        'form': form,
        'product': product,
        'title': f"Edit {product.name}",
        'existing_images': product.images.all()
    })


@login_required
def product_delete_view(request, pk):
    """
    Seller deletes their own product, or Platform Admin deletes any product on the platform.
    """
    if request.user.is_platform_admin:
        product = get_object_or_404(Product, pk=pk)
        prod_name = product.name
        product.delete()
        messages.success(request, f"Admin Action: Product '{prod_name}' has been permanently deleted from the catalog.")
        return redirect('dashboard:admin_hub')
    elif request.user.is_seller:
        product = get_object_or_404(Product, pk=pk, seller=request.user)
        prod_name = product.name
        product.delete()
        messages.success(request, f"Product '{prod_name}' has been removed from your boutique.")
        return redirect('dashboard:seller_products')
    else:
        messages.error(request, "Permission denied. Only authorized sellers or platform administrators can delete products.")
        return redirect('home')


@seller_required
def product_image_delete_view(request, image_id):
    """
    Delete a specific thumbnail from product image gallery.
    """
    img = get_object_or_404(ProductImage, pk=image_id, product__seller=request.user)
    product_pk = img.product.pk
    img.delete()
    messages.info(request, "Product image removed.")
    return redirect('products:edit', pk=product_pk)


@seller_required
def seller_products_list_view(request):
    """
    Dedicated view for seller's catalog management.
    """
    products = Product.objects.filter(seller=request.user).select_related('category').prefetch_related('images').order_by('-created_at')
    return render(request, 'seller/seller_products.html', {'products': products})
