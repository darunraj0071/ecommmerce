from django.conf import settings

def platform_context(request):
    """
    Global context processor providing DMSD FASHION info, intro animation state,
    and cart count across all templates.
    """
    # Force replay if explicitly requested (?intro=1 or ?replay=1)
    if request.GET.get('intro') == '1' or request.GET.get('replay') == '1':
        request.session['intro_shown'] = False
        show_intro = True
    else:
        show_intro = not request.session.get('intro_shown', False)

    cart_count = 0
    if request.user.is_authenticated:
        try:
            from cart.models import Cart
            cart = Cart.objects.filter(user=request.user).first()
            if cart:
                cart_count = cart.items.count()
        except Exception:
            cart_count = 0
    else:
        session_cart = request.session.get('cart', {})
        cart_count = sum(item.get('quantity', 1) for item in session_cart.values())

    categories = []
    try:
        from categories.models import Category
        categories = Category.objects.filter(is_active=True).prefetch_related('subcategories')
    except Exception:
        categories = []

    platform_broadcasts = []
    if request.user.is_authenticated:
        try:
            from dashboard.models import PlatformBroadcast
            from django.db.models import Q
            user_role = getattr(request.user, 'role', 'buyer')
            platform_broadcasts = PlatformBroadcast.objects.filter(
                is_active=True
            ).filter(
                Q(target_audience='all') | Q(target_audience=user_role)
            ).order_by('-created_at')[:3]
        except Exception:
            platform_broadcasts = []

    recent_searches = request.session.get('recent_searches', [])[:6]

    return {
        'PLATFORM_NAME': 'DMSD FASHION | Multi-Vendor Fashion & Inventory Hub',
        'SHOW_INTRO': show_intro,
        'CART_COUNT': cart_count,
        'GLOBAL_CATEGORIES': categories,
        'PLATFORM_BROADCASTS': platform_broadcasts,
        'RECENT_SEARCHES': recent_searches,
        'RAZORPAY_KEY_ID': getattr(settings, 'RAZORPAY_KEY_ID', ''),
        'SUPPORT_PHONE': getattr(settings, 'SUPPORT_PHONE', '+91 63748 70794'),
        'SUPPORT_EMAIL': getattr(settings, 'SUPPORT_EMAIL', 'darunraj365@gmail.com'),
    }
