import uuid
from decimal import Decimal
from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify


class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=120, unique=True)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['order', 'name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Product(models.Model):
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=280, unique=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    subtitle_spec = models.CharField(max_length=255, help_text="e.g. 35 ml · small brass tumbler")
    price = models.DecimalField(max_digits=10, decimal_places=2, help_text="Selling price in ₹")
    original_price = models.DecimalField(max_digits=10, decimal_places=2, help_text="Original strikethrough price in ₹")
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    static_image = models.CharField(max_length=255, blank=True, help_text="Relative static image path")
    description = models.TextField()
    material = models.CharField(max_length=100, default='100% Pure Brass (Peetal)')
    dimensions = models.CharField(max_length=100, blank=True)
    weight = models.CharField(max_length=100, blank=True)
    stock = models.PositiveIntegerField(default=50)
    is_available = models.BooleanField(default=True)
    is_new = models.BooleanField(default=True)
    is_bestseller = models.BooleanField(default=False)
    is_featured = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name)
            slug = base_slug
            count = 1
            while Product.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{count}"
                count += 1
            self.slug = slug
        super().save(*args, **kwargs)

    @property
    def discount_percentage(self):
        if self.original_price and self.original_price > self.price:
            diff = self.original_price - self.price
            return int(round((diff / self.original_price) * 100))
        return 0

    @property
    def image_url(self):
        if self.image:
            return self.image.url
        if self.static_image:
            return f"/static/{self.static_image}"
        return "/static/images/products/pooja-glass.jpg"

    @property
    def has_variants(self):
        return self.variants.exists()

    @property
    def default_variant(self):
        return self.variants.filter(is_default=True).first() or self.variants.first()


class ProductVariant(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='variants')
    size_label = models.CharField(max_length=60, help_text="e.g. '35 ml', '140 ml', '5 cm', 'Small'")
    price = models.DecimalField(max_digits=10, decimal_places=2, help_text="Selling price for this size in ₹")
    original_price = models.DecimalField(max_digits=10, decimal_places=2, help_text="Original M.R.P. in ₹")
    subtitle_spec = models.CharField(max_length=255, blank=True, help_text="Specific dimensions / capacity / weight for this size")
    dimensions = models.CharField(max_length=100, blank=True)
    weight = models.CharField(max_length=100, blank=True)
    stock = models.PositiveIntegerField(default=50)
    is_default = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'price']

    def __str__(self):
        return f"{self.product.name} - {self.size_label} (₹{self.price})"

    @property
    def discount_percentage(self):
        if self.original_price and self.original_price > self.price:
            diff = self.original_price - self.price
            return int(round((diff / self.original_price) * 100))
        return 0


class CartItem(models.Model):
    session_key = models.CharField(max_length=64, blank=True, null=True, db_index=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True, related_name='cart_items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    variant = models.ForeignKey(ProductVariant, on_delete=models.SET_NULL, blank=True, null=True)
    quantity = models.PositiveIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        v_name = f" ({self.variant.size_label})" if self.variant else ""
        return f"{self.quantity} x {self.product.name}{v_name}"

    @property
    def unit_price(self):
        if self.variant:
            return self.variant.price
        return self.product.price

    @property
    def subtotal(self):
        return self.unit_price * self.quantity

    @property
    def item_name_with_size(self):
        if self.variant:
            return f"{self.product.name} ({self.variant.size_label})"
        return self.product.name


class Order(models.Model):
    STATUS_CHOICES = [
        ('ORDER_CONFIRMED', 'Order Confirmed'),
        ('HANDCRAFTED_PACKED', 'Handcrafted & Packed'),
        ('DISPATCHED', 'Dispatched'),
        ('OUT_FOR_DELIVERY', 'Out for Delivery'),
        ('DELIVERED', 'Delivered'),
        ('CANCELLED', 'Cancelled'),
    ]

    order_number = models.CharField(max_length=40, unique=True, editable=False)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, blank=True, null=True, related_name='orders')
    full_name = models.CharField(max_length=150)
    email = models.EmailField()
    phone = models.CharField(max_length=25)
    address_line1 = models.CharField(max_length=255)
    address_line2 = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    country = models.CharField(max_length=50, default='India')

    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    shipping_cost = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)

    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='ORDER_CONFIRMED')
    payment_method = models.CharField(max_length=50, default='Razorpay (Secure Online)')
    razorpay_order_id = models.CharField(max_length=100, blank=True, null=True)
    razorpay_payment_id = models.CharField(max_length=100, blank=True, null=True)
    razorpay_signature = models.CharField(max_length=255, blank=True, null=True)
    is_paid = models.BooleanField(default=False)
    paid_at = models.DateTimeField(blank=True, null=True)

    tracking_number = models.CharField(max_length=60, blank=True)
    courier_name = models.CharField(max_length=100, default='Blue Dart Express')
    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Order #{self.order_number} - {self.full_name}"

    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = f"KRP-{uuid.uuid4().hex[:8].upper()}"
        if not self.tracking_number and self.is_paid:
            self.tracking_number = f"IND-EXP-{uuid.uuid4().hex[:7].upper()}"
        super().save(*args, **kwargs)

    @property
    def status_step(self):
        mapping = {
            'ORDER_CONFIRMED': 1,
            'HANDCRAFTED_PACKED': 2,
            'DISPATCHED': 3,
            'OUT_FOR_DELIVERY': 4,
            'DELIVERED': 5,
            'CANCELLED': 0,
        }
        return mapping.get(self.status, 1)


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)
    variant = models.ForeignKey(ProductVariant, on_delete=models.SET_NULL, null=True, blank=True)
    product_name = models.CharField(max_length=255)
    size_label = models.CharField(max_length=60, blank=True)
    product_subtitle = models.CharField(max_length=255, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.quantity} x {self.product_name}"

    @property
    def item_total(self):
        return self.price * self.quantity


class CustomerAddress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='addresses')
    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=25)
    address_line1 = models.CharField(max_length=255)
    address_line2 = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.full_name} - {self.city}, {self.state}"
