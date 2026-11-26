from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('shop/', views.shop_view, name='shop'),
    path('product/<slug:slug>/', views.product_detail_view, name='product_detail'),
    path('search/', views.search_view, name='search'),

    # Cart
    path('cart/', views.cart_view, name='cart'),
    path('cart/json/', views.cart_json_view, name='cart_json'),
    path('cart/add/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/', views.update_cart_item, name='update_cart_item'),

    # Checkout & Razorpay
    path('checkout/', views.checkout_view, name='checkout'),
    path('checkout/verify/', views.verify_payment, name='verify_payment'),
    path('order/success/<str:order_number>/', views.order_success_view, name='order_success'),

    # Orders & Tracking
    path('orders/', views.orders_view, name='orders'),
    path('track/<str:order_number>/', views.track_order_view, name='track_order'),

    # Auth
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
]
