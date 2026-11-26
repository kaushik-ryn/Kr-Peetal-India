from .models import CartItem, Category, Product


def cart_context(request):
    cart_items = []
    cart_count = 0
    cart_subtotal = 0

    session_key = request.session.session_key
    if not session_key:
        request.session.create()
        request.session.modified = True
        session_key = request.session.session_key

    if request.user.is_authenticated:
        # Merge session cart items into user cart items if any exist
        if session_key:
            session_items = CartItem.objects.filter(session_key=session_key, user__isnull=True)
            for s_item in session_items:
                user_item, created = CartItem.objects.get_or_create(
                    user=request.user,
                    product=s_item.product,
                    defaults={'quantity': s_item.quantity}
                )
                if not created:
                    user_item.quantity += s_item.quantity
                    user_item.save()
                s_item.delete()

        cart_items = CartItem.objects.filter(user=request.user).select_related('product')
    else:
        cart_items = CartItem.objects.filter(session_key=session_key).select_related('product')

    for item in cart_items:
        cart_count += item.quantity
        cart_subtotal += item.subtotal

    categories = Category.objects.all().order_by('order', 'name')

    # Popular pure brass essentials for sidebar quick-add (e.g. Pooja Glass ₹299, Amra Pallav ₹389, Medium Pooja Plate ₹399)
    quick_add_products = list(Product.objects.filter(is_available=True).order_by('price')[:3])

    return {
        'cart_items': cart_items,
        'cart_count': cart_count,
        'cart_subtotal': cart_subtotal,
        'nav_categories': categories,
        'quick_add_products': quick_add_products,
    }

