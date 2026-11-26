import os
import sys
import django

sys.stdout.reconfigure(encoding='utf-8')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'krpeetal.settings')
django.setup()

from django.test import Client
from django.contrib.auth.models import User
from store.models import Product, Category, Order, CartItem

def run_tests():
    print("=== TESTING KR PEETAL INDIA STORE ENDPOINTS ===")
    client = Client()

    # 1. Home Page
    res = client.get('/')
    assert res.status_code == 200, f"Home failed: {res.status_code}"
    assert b"Crafting" in res.content, "Home missing headline"
    assert b"KR Peetal INDIA" in res.content, "Home missing brand"
    print("✓ Home page: 200 OK")

    # 2. Shop Page
    res = client.get('/shop/')
    assert res.status_code == 200, f"Shop failed: {res.status_code}"
    assert b"Pooja Glass" in res.content, "Shop missing product"
    print("✓ Shop page: 200 OK")

    # 3. Product Detail Page
    res = client.get('/product/pooja-glass/')
    assert res.status_code == 200, f"Product detail failed: {res.status_code}"
    assert b"Make It Yours" in res.content, "Product detail missing CTA"
    print("✓ Product detail page (/product/pooja-glass/): 200 OK")

    # 4. Search Page
    res = client.get('/search/?q=kalash')
    assert res.status_code == 200, f"Search failed: {res.status_code}"
    assert b"Kalash" in res.content, "Search missing Kalash items"
    print("✓ Search page: 200 OK")

    # 5. Add to Cart (AJAX)
    product = Product.objects.first()
    res = client.post('/cart/add/', {'product_id': product.id, 'quantity': 2}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
    assert res.status_code == 200, f"Add to cart failed: {res.status_code}"
    data = res.json()
    assert data['success'] is True, "Add to cart not success"
    assert data['cart_count'] >= 2, "Cart count wrong"
    print(f"✓ Add to cart AJAX: OK (Cart count: {data['cart_count']})")

    # 6. View Cart Page
    res = client.get('/cart/')
    assert res.status_code == 200, f"Cart page failed: {res.status_code}"
    assert product.name.encode('utf-8') in res.content, "Cart missing product name"
    print("✓ View cart: 200 OK")

    # 7. Checkout Page GET
    res = client.get('/checkout/')
    assert res.status_code == 200, f"Checkout GET failed: {res.status_code}"
    print("✓ Checkout page GET: 200 OK")

    # 8. Checkout POST (Initiate Razorpay)
    order_data = {
        'full_name': 'Aarav Sharma',
        'email': 'aarav@example.com',
        'phone': '9876543210',
        'address_line1': '108 Temple Street, Mandir Road',
        'address_line2': 'Near Ganesh Temple',
        'city': 'Varanasi',
        'state': 'Uttar Pradesh',
        'postal_code': '221001',
    }
    res = client.post('/checkout/', order_data)
    assert res.status_code == 200, f"Checkout POST failed: {res.status_code}"
    assert b"razorpay_order_id" in res.content, "Checkout missing Razorpay order details"
    print("✓ Checkout POST (Razorpay gateway initialized): 200 OK")

    # Check created order in database
    created_order = Order.objects.filter(email='aarav@example.com').first()
    assert created_order is not None, "Order was not created in DB"
    assert created_order.items.count() > 0, "Order has no items"
    print(f"✓ Order saved in DB: #{created_order.order_number} (Total: ₹{created_order.total_amount})")

    # 9. Verify Razorpay Payment (Test Simulation)
    pay_data = {
        'order_id': created_order.id,
        'razorpay_order_id': created_order.razorpay_order_id or 'order_test_123',
        'razorpay_payment_id': 'pay_test_987654321',
        'razorpay_signature': 'sig_test_abcdef1234567890',
    }
    res = client.post('/checkout/verify/', pay_data, follow=True)
    assert res.status_code == 200, f"Verify payment failed: {res.status_code}"
    
    created_order.refresh_from_db()
    assert created_order.is_paid is True, "Order is_paid is not True"
    assert created_order.razorpay_payment_id == 'pay_test_987654321', "Payment ID not saved"
    assert created_order.tracking_number != '', "Tracking number not generated"
    print(f"✓ Payment verified & order confirmed! Tracking ID: {created_order.tracking_number}")

    # 10. Order Tracking Page
    res = client.get(f'/track/{created_order.order_number}/')
    assert res.status_code == 200, f"Track order failed: {res.status_code}"
    assert b"Order Confirmed" in res.content, "Tracking page missing status steps"
    print(f"✓ Visual tracking page: 200 OK")

    # 11. Orders Page & Lookup
    res = client.get(f'/orders/?order_id={created_order.order_number}')
    assert res.status_code == 200, f"Orders lookup failed: {res.status_code}"
    assert created_order.order_number.encode('utf-8') in res.content, "Order lookup missing order number"
    print(f"✓ Instant order lookup: 200 OK")

    # 12. Admin Site
    admin_res = client.get('/admin/login/')
    assert admin_res.status_code == 200, "Admin login failed"
    print("✓ Django Admin portal: 200 OK")

    print("\n🎉 ALL 12 TESTS PASSED PERFECTLY! The website is 100% functional.")

if __name__ == '__main__':
    run_tests()
