from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Product, ProductVariant, CartItem, Order, OrderItem, CustomerAddress


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'order', 'product_count')
    prepopulated_fields = {'slug': ('name',)}
    search_fields = ('name',)
    ordering = ('order', 'name')

    def product_count(self, obj):
        return obj.products.count()
    product_count.short_description = 'Total Products'


class ProductVariantInline(admin.TabularInline):
    model = ProductVariant
    extra = 1
    fields = ('size_label', 'price', 'original_price', 'subtitle_spec', 'stock', 'is_default', 'order')


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('image_preview', 'name', 'category', 'price_display', 'original_price_display', 'discount_display', 'variant_count', 'stock', 'is_available', 'is_featured', 'is_new')
    list_filter = ('category', 'is_available', 'is_featured', 'is_new', 'is_bestseller')
    search_fields = ('name', 'subtitle_spec', 'description')
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ('stock', 'is_available', 'is_featured', 'is_new')
    inlines = [ProductVariantInline]

    def variant_count(self, obj):
        count = obj.variants.count()
        return f"{count} sizes" if count else "Single"
    variant_count.short_description = 'Size Variants'
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'slug', 'category', 'subtitle_spec', 'description')
        }),
        ('Pricing & Discount', {
            'fields': ('price', 'original_price')
        }),
        ('Imagery', {
            'fields': ('image', 'static_image')
        }),
        ('Specifications & Inventory', {
            'fields': ('material', 'dimensions', 'weight', 'stock', 'is_available')
        }),
        ('Merchandising Flags', {
            'fields': ('is_featured', 'is_new', 'is_bestseller')
        }),
    )

    def image_preview(self, obj):
        url = obj.image_url
        return format_html('<img src="{}" style="width: 50px; height: 50px; object-fit: contain; border-radius: 4px; background: #faf7f2;" />', url)
    image_preview.short_description = 'Image'

    def price_display(self, obj):
        return f"₹{obj.price}"
    price_display.short_description = 'Selling Price'

    def original_price_display(self, obj):
        return f"₹{obj.original_price}"
    original_price_display.short_description = 'Original Price'

    def discount_display(self, obj):
        return f"-{obj.discount_percentage}%"
    discount_display.short_description = 'Discount'


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'product_name', 'product_subtitle', 'price', 'quantity', 'item_total')
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'full_name', 'phone', 'total_amount_display', 'status_badge', 'payment_status', 'tracking_number', 'created_at')
    list_filter = ('status', 'is_paid', 'created_at')
    search_fields = ('order_number', 'full_name', 'phone', 'email', 'tracking_number')
    inlines = [OrderItemInline]
    readonly_fields = ('order_number', 'created_at', 'updated_at', 'razorpay_order_id', 'razorpay_payment_id', 'razorpay_signature')
    list_editable = ()

    fieldsets = (
        ('Order Identification', {
            'fields': ('order_number', 'status', 'created_at', 'updated_at')
        }),
        ('Customer & Delivery Details', {
            'fields': ('user', 'full_name', 'email', 'phone', 'address_line1', 'address_line2', 'city', 'state', 'postal_code', 'country')
        }),
        ('Financials', {
            'fields': ('subtotal', 'shipping_cost', 'total_amount')
        }),
        ('Payment Gateway Details (Razorpay)', {
            'fields': ('is_paid', 'paid_at', 'payment_method', 'razorpay_order_id', 'razorpay_payment_id', 'razorpay_signature')
        }),
        ('Fulfillment & Tracking', {
            'fields': ('courier_name', 'tracking_number', 'notes')
        }),
    )

    def total_amount_display(self, obj):
        return f"₹{obj.total_amount}"
    total_amount_display.short_description = 'Total'

    def status_badge(self, obj):
        colors = {
            'ORDER_CONFIRMED': '#1e40af',
            'HANDCRAFTED_PACKED': '#854d0e',
            'DISPATCHED': '#6b21a8',
            'OUT_FOR_DELIVERY': '#c2410c',
            'DELIVERED': '#15803d',
            'CANCELLED': '#b91c1c',
        }
        color = colors.get(obj.status, '#374151')
        return format_html('<span style="background: {}; color: #fff; padding: 3px 8px; border-radius: 4px; font-weight: 600; font-size: 11px;">{}</span>', color, obj.get_status_display())
    status_badge.short_description = 'Status'

    def payment_status(self, obj):
        if obj.is_paid:
            return format_html('<span style="color: #15803d; font-weight: 700;">✓ PAID</span>')
        return format_html('<span style="color: #b91c1c; font-weight: 700;">✗ PENDING</span>')
    payment_status.short_description = 'Payment'


@admin.register(CustomerAddress)
class CustomerAddressAdmin(admin.ModelAdmin):
    list_display = ('user', 'full_name', 'phone', 'city', 'state', 'postal_code', 'is_default')
    list_filter = ('state', 'is_default')
    search_fields = ('full_name', 'phone', 'city', 'user__username')


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('product', 'quantity', 'user', 'session_key', 'created_at')
