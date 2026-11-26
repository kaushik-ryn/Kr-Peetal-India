import json
from decimal import Decimal
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, HttpResponseBadRequest
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.conf import settings
from django.utils import timezone
from django.views.decorators.http import require_POST

from .models import Category, Product, ProductVariant, CartItem, Order, OrderItem, CustomerAddress
from .forms import CheckoutForm, CustomerRegistrationForm, CustomerAddressForm
from .razorpay_client import RazorpayClient


def _get_cart_items(request):
    session_key = request.session.session_key
    if not session_key:
        request.session.create()
        request.session.modified = True
        session_key = request.session.session_key

    if request.user.is_authenticated:
        return CartItem.objects.filter(user=request.user).select_related('product', 'variant')
    else:
        return CartItem.objects.filter(session_key=session_key).select_related('product', 'variant')


def _serialize_cart(request):
    cart_items = _get_cart_items(request)
    total_count = sum(i.quantity for i in cart_items)
    subtotal = sum(i.subtotal for i in cart_items)
    items_data = [
        {
            'id': item.id,
            'product_id': item.product.id,
            'name': item.product.name,
            'variant_id': item.variant.id if item.variant else None,
            'size_label': item.variant.size_label if item.variant else '',
            'display_name': item.item_name_with_size,
            'subtitle': item.variant.subtitle_spec if (item.variant and item.variant.subtitle_spec) else item.product.subtitle_spec,
            'price': str(item.unit_price),
            'quantity': item.quantity,
            'subtotal': str(item.subtotal),
            'image_url': item.product.image_url,
            'url': f"/product/{item.product.slug}/",
        }
        for item in cart_items
    ]
    return {
        'success': True,
        'cart_count': total_count,
        'cart_subtotal': str(subtotal),
        'items': items_data,
    }


def cart_json_view(request):
    return JsonResponse(_serialize_cart(request))


def home_view(request):
    categories = Category.objects.all().order_by('order', 'name')
    featured_products = Product.objects.filter(is_available=True, is_featured=True).order_by('-is_new', 'id')[:12]
    all_products = Product.objects.filter(is_available=True).order_by('id')[:24]

    context = {
        'categories': categories,
        'featured_products': featured_products,
        'all_products': all_products,
    }
    return render(request, 'store/home.html', context)


def shop_view(request):
    category_slug = request.GET.get('category')
    sort_by = request.GET.get('sort', 'featured')
    search_query = request.GET.get('q', '').strip()

    products = Product.objects.filter(is_available=True)

    selected_category = None
    if category_slug and category_slug != 'all':
        selected_category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=selected_category)

    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(subtitle_spec__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(category__name__icontains=search_query)
        )

    if sort_by == 'price_low':
        products = products.order_by('price')
    elif sort_by == 'price_high':
        products = products.order_by('-price')
    elif sort_by == 'newest':
        products = products.order_by('-created_at')
    elif sort_by == 'bestseller':
        products = products.order_by('-is_bestseller', '-created_at')
    else:
        products = products.order_by('-is_featured', '-is_new', 'id')

    categories = Category.objects.all().order_by('order', 'name')

    context = {
        'products': products,
        'categories': categories,
        'selected_category': selected_category,
        'sort_by': sort_by,
        'search_query': search_query,
        'product_count': products.count(),
    }
    return render(request, 'store/shop.html', context)


def product_detail_view(request, slug):
    product = get_object_or_404(Product, slug=slug, is_available=True)
    variants = product.variants.all().order_by('order', 'price')
    default_variant = product.default_variant
    related_products = Product.objects.filter(
        category=product.category,
        is_available=True
    ).exclude(id=product.id)[:4]

    context = {
        'product': product,
        'variants': variants,
        'default_variant': default_variant,
        'related_products': related_products,
    }
    return render(request, 'store/product_detail.html', context)


def search_view(request):
    query = request.GET.get('q', '').strip()
    products = Product.objects.none()

    if query:
        products = Product.objects.filter(
            is_available=True
        ).filter(
            Q(name__icontains=query) |
            Q(subtitle_spec__icontains=query) |
            Q(description__icontains=query) |
            Q(category__name__icontains=query)
        ).distinct()

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        results = [
            {
                'name': p.name,
                'slug': p.slug,
                'subtitle': p.subtitle_spec,
                'price': str(p.price),
                'original_price': str(p.original_price),
                'image_url': p.image_url,
                'url': f"/product/{p.slug}/",
            }
            for p in products[:6]
        ]
        return JsonResponse({'results': results})

    categories = Category.objects.all()
    context = {
        'query': query,
        'products': products,
        'categories': categories,
        'product_count': products.count(),
    }
    return render(request, 'store/search.html', context)


@require_POST
def add_to_cart(request):
    product_id = request.POST.get('product_id')
    variant_id = request.POST.get('variant_id')
    try:
        quantity = int(request.POST.get('quantity', 1))
        if quantity < 1:
            quantity = 1
    except (ValueError, TypeError):
        quantity = 1

    product = get_object_or_404(Product, id=product_id, is_available=True)

    variant = None
    if variant_id:
        try:
            variant = ProductVariant.objects.get(id=variant_id, product=product)
        except (ProductVariant.DoesNotExist, ValueError):
            variant = None
    if not variant and product.has_variants:
        variant = product.default_variant

    session_key = request.session.session_key
    if not session_key:
        request.session.create()
        request.session.modified = True
        session_key = request.session.session_key

    if request.user.is_authenticated:
        cart_item, created = CartItem.objects.get_or_create(
            user=request.user,
            product=product,
            variant=variant,
            defaults={'quantity': quantity}
        )
        if not created:
            cart_item.quantity += quantity
            cart_item.save()
    else:
        cart_item, created = CartItem.objects.get_or_create(
            session_key=session_key,
            product=product,
            variant=variant,
            defaults={'quantity': quantity}
        )
        if not created:
            cart_item.quantity += quantity
            cart_item.save()

    request.session.modified = True
    request.session.save()

    item_label = f"{product.name} ({variant.size_label})" if variant else product.name

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        data = _serialize_cart(request)
        data['message'] = f'"{item_label}" added to your sacred bag!'
        data['added_product_id'] = product.id
        return JsonResponse(data)

    messages.success(request, f'"{item_label}" added to your cart!')
    return redirect('cart')
    return redirect('cart')


def cart_view(request):
    cart_items = _get_cart_items(request)
    subtotal = sum(item.subtotal for item in cart_items)
    shipping = Decimal('0.00')
    total = subtotal + shipping

    context = {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'shipping': shipping,
        'total': total,
    }
    return render(request, 'store/cart.html', context)


@require_POST
def update_cart_item(request):
    item_id = request.POST.get('item_id')
    action = request.POST.get('action')  # 'increase', 'decrease', 'remove'

    if not item_id:
        return JsonResponse({'success': False, 'error': 'Missing item_id'}, status=400)

    try:
        cart_item = CartItem.objects.select_related('product').get(id=item_id)
    except CartItem.DoesNotExist:
        # If item was already removed, gracefully return current cart state
        return JsonResponse(_serialize_cart(request))

    session_key = request.session.session_key
    if not session_key:
        request.session.create()
        request.session.modified = True
        session_key = request.session.session_key

    # Resilient ownership validation: allow user or active session
    is_owner = False
    if request.user.is_authenticated:
        if cart_item.user == request.user:
            is_owner = True
        elif cart_item.user is None and (cart_item.session_key == session_key or not cart_item.session_key):
            cart_item.user = request.user
            cart_item.save()
            is_owner = True
    else:
        if cart_item.session_key == session_key:
            is_owner = True
        elif cart_item.user is None:
            # Associate item with this guest session
            cart_item.session_key = session_key
            cart_item.save()
            is_owner = True

    if not is_owner:
        return JsonResponse({'success': False, 'error': 'Unauthorized'}, status=403)

    if action == 'increase':
        cart_item.quantity += 1
        cart_item.save()
    elif action == 'decrease':
        if cart_item.quantity > 1:
            cart_item.quantity -= 1
            cart_item.save()
        else:
            cart_item.delete()
    elif action == 'remove':
        cart_item.delete()

    request.session.modified = True
    request.session.save()

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse(_serialize_cart(request))

    return redirect('cart')


def checkout_view(request):
    cart_items = _get_cart_items(request)
    if not cart_items.exists():
        messages.warning(request, "Your cart is currently empty. Please add items to proceed.")
        return redirect('shop')

    subtotal = sum(item.subtotal for item in cart_items)
    shipping_cost = Decimal('0.00')
    total_amount = subtotal + shipping_cost

    initial_data = {}
    saved_addresses = []
    if request.user.is_authenticated:
        initial_data = {
            'full_name': f"{request.user.first_name} {request.user.last_name}".strip() or request.user.username,
            'email': request.user.email,
        }
        saved_addresses = CustomerAddress.objects.filter(user=request.user)
        default_addr = saved_addresses.filter(is_default=True).first() or saved_addresses.first()
        if default_addr:
            initial_data.update({
                'phone': default_addr.phone,
                'address_line1': default_addr.address_line1,
                'address_line2': default_addr.address_line2,
                'city': default_addr.city,
                'state': default_addr.state,
                'postal_code': default_addr.postal_code,
            })

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            if request.user.is_authenticated:
                order.user = request.user
            order.subtotal = subtotal
            order.shipping_cost = shipping_cost
            order.total_amount = total_amount
            order.status = 'ORDER_CONFIRMED'
            order.payment_method = 'Razorpay (Secure Online)'
            order.save()

            # Create Order Items
            for item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    product=item.product,
                    variant=item.variant,
                    product_name=item.product.name,
                    size_label=item.variant.size_label if item.variant else '',
                    product_subtitle=item.variant.subtitle_spec if (item.variant and item.variant.subtitle_spec) else item.product.subtitle_spec,
                    price=item.unit_price,
                    quantity=item.quantity
                )

            # Optionally save customer address
            if request.user.is_authenticated and form.cleaned_data.get('save_address'):
                CustomerAddress.objects.get_or_create(
                    user=request.user,
                    address_line1=order.address_line1,
                    city=order.city,
                    postal_code=order.postal_code,
                    defaults={
                        'full_name': order.full_name,
                        'phone': order.phone,
                        'address_line2': order.address_line2,
                        'state': order.state,
                        'is_default': True,
                    }
                )

            # Initialize Razorpay Order
            client = RazorpayClient()
            rzp_order = client.create_order(
                amount=total_amount,
                receipt=order.order_number,
                notes={'order_id': order.order_number, 'email': order.email}
            )

            order.razorpay_order_id = rzp_order.get('id')
            order.save()

            context = {
                'order': order,
                'cart_items': cart_items,
                'subtotal': subtotal,
                'total_amount': total_amount,
                'razorpay_order_id': rzp_order.get('id'),
                'razorpay_amount': rzp_order.get('amount'),
                'razorpay_currency': rzp_order.get('currency', 'INR'),
                'razorpay_key_id': client.key_id,
                'razorpay_mode': rzp_order.get('mode', 'test_sandbox'),
            }
            return render(request, 'store/payment_gateway.html', context)
    else:
        form = CheckoutForm(initial=initial_data)

    context = {
        'form': form,
        'cart_items': cart_items,
        'subtotal': subtotal,
        'shipping_cost': shipping_cost,
        'total_amount': total_amount,
        'saved_addresses': saved_addresses,
    }
    return render(request, 'store/checkout.html', context)


@require_POST
def verify_payment(request):
    order_id = request.POST.get('order_id')
    razorpay_order_id = request.POST.get('razorpay_order_id')
    razorpay_payment_id = request.POST.get('razorpay_payment_id')
    razorpay_signature = request.POST.get('razorpay_signature')

    order = get_object_or_404(Order, id=order_id)

    client = RazorpayClient()
    is_valid = client.verify_payment_signature(
        razorpay_order_id=razorpay_order_id,
        razorpay_payment_id=razorpay_payment_id,
        razorpay_signature=razorpay_signature
    )

    if not is_valid:
        messages.error(request, "Payment verification failed. Please try again or contact customer care.")
        return redirect('checkout')

    # Update Order
    order.is_paid = True
    order.status = 'ORDER_CONFIRMED'
    order.razorpay_payment_id = razorpay_payment_id
    order.razorpay_signature = razorpay_signature
    order.paid_at = timezone.now()
    if not order.tracking_number:
        import uuid
        order.tracking_number = f"KRP-EXP-{uuid.uuid4().hex[:7].upper()}"
    order.save()

    # Decrement stock for ordered items
    for item in order.items.all():
        if item.product and item.product.stock >= item.quantity:
            item.product.stock -= item.quantity
            item.product.save()

    # Clear Cart
    cart_items = _get_cart_items(request)
    cart_items.delete()

    messages.success(request, f"Payment successful! Order #{order.order_number} confirmed.")
    return redirect('order_success', order_number=order.order_number)


def order_success_view(request, order_number):
    order = get_object_or_404(Order, order_number=order_number)
    return render(request, 'store/order_success.html', {'order': order})


def orders_view(request):
    user_orders = []
    if request.user.is_authenticated:
        user_orders = Order.objects.filter(user=request.user).order_by('-created_at')

    # If guest submits lookup form
    lookup_order = None
    lookup_query = request.GET.get('order_id', '').strip()
    phone_query = request.GET.get('phone', '').strip()

    if lookup_query:
        qs = Order.objects.filter(order_number__iexact=lookup_query)
        if phone_query:
            qs = qs.filter(phone__icontains=phone_query[-10:])
        lookup_order = qs.first()
        if not lookup_order:
            messages.info(request, f"No order found matching '{lookup_query}'. Please verify your Order ID.")

    context = {
        'user_orders': user_orders,
        'lookup_order': lookup_order,
        'lookup_query': lookup_query,
    }
    return render(request, 'store/orders.html', context)


def track_order_view(request, order_number):
    order = get_object_or_404(Order, order_number=order_number)
    return render(request, 'store/order_tracking.html', {'order': order})


def register_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = CustomerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            login(request, user)
            messages.success(request, f"Welcome to KR Peetal INDIA, {user.first_name or user.username}!")
            return redirect('home')
    else:
        form = CustomerRegistrationForm()

    return render(request, 'store/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.first_name or user.username}!")
            next_url = request.GET.get('next') or 'home'
            return redirect(next_url)
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()

    return render(request, 'store/login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('home')
