from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator
from django.db.models import Sum
from decimal import Decimal

# Orders and Cart models for the multi-vendor e-commerce platform


class Cart(models.Model):
    """Shopping cart model"""
    
    user = models.OneToOneField(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='cart'
    )
    session_id = models.CharField(max_length=100, blank=True, null=True)
    
    # Cart totals
    subtotal = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00
    )
    discount_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00
    )
    tax_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00
    )
    shipping_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00
    )
    total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00
    )
    
    # Coupon
    coupon_code = models.CharField(max_length=50, blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'carts'
        verbose_name = _('Cart')
        verbose_name_plural = _('Carts')
    
    def __str__(self):
        return f"Cart - {self.user.email}"
    
    def calculate_totals(self):
        """Calculate cart totals based on items"""
        items = self.items.all()
        self.subtotal = sum(item.subtotal for item in items)
        # compute tax according to German VAT (19%)
        self.tax_amount = self.subtotal * Decimal('0.19')
        self.total = self.subtotal - self.discount_amount + self.tax_amount + self.shipping_amount
        self.save(update_fields=['subtotal', 'discount_amount', 'tax_amount', 'shipping_amount', 'total'])


class CartItem(models.Model):
    """Individual items in a cart"""
    
    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,
        related_name='items'
    )
    product = models.ForeignKey(
        'products.Product',
        on_delete=models.CASCADE,
        related_name='cart_items'
    )
    variant = models.ForeignKey(
        'products.ProductVariant',
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name='cart_items'
    )
    quantity = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)]
    )
    unit_price = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'cart_items'
        unique_together = [['cart', 'product', 'variant']]
        verbose_name = _('Cart Item')
        verbose_name_plural = _('Cart Items')
    
    def __str__(self):
        return f"{self.product.name} x {self.quantity}"
    
    @property
    def subtotal(self):
        return self.unit_price * self.quantity
    
    def save(self, *args, **kwargs):
        # Set unit price from product/variant
        if not self.unit_price:
            if self.variant:
                self.unit_price = self.variant.final_price
            else:
                self.unit_price = self.product.price
        super().save(*args, **kwargs)
        self.cart.calculate_totals()


class Order(models.Model):
    """Order model for the multi-vendor platform"""
    
    class OrderStatus(models.TextChoices):
        PENDING = 'pending', _('Pending')
        CONFIRMED = 'confirmed', _('Confirmed')
        PROCESSING = 'processing', _('Processing')
        SHIPPED = 'shipped', _('Shipped')
        OUT_FOR_DELIVERY = 'out_for_delivery', _('Out for Delivery')
        DELIVERED = 'delivered', _('Delivered')
        CANCELLED = 'cancelled', _('Cancelled')
        REFUNDED = 'refunded', _('Refunded')
        RETURNED = 'returned', _('Returned')
    
    class PaymentStatus(models.TextChoices):
        PENDING = 'pending', _('Pending')
        PAID = 'paid', _('Paid')
        FAILED = 'failed', _('Failed')
        REFUNDED = 'refunded', _('Refunded')
        PARTIALLY_REFUNDED = 'partially_refunded', _('Partially Refunded')
    
    # Order identification
    order_number = models.CharField(max_length=50, unique=True)
    
    # Customer
    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='orders'
    )
    
    # Order totals
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)
    discount_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00
    )
    tax_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00
    )
    shipping_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00
    )
    total = models.DecimalField(max_digits=12, decimal_places=2)
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=OrderStatus.choices,
        default=OrderStatus.PENDING
    )
    payment_status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING
    )
    
    # Shipping Address
    shipping_address = models.JSONField()
    billing_address = models.JSONField()
    
    # Contact
    contact_email = models.EmailField()
    contact_phone = models.CharField(max_length=20)
    
    # Notes
    customer_note = models.TextField(blank=True, null=True)
    internal_note = models.TextField(blank=True, null=True)
    
    # Coupon
    coupon_code = models.CharField(max_length=50, blank=True, null=True)
    coupon_discount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00
    )
    
    # Payment
    payment_method = models.CharField(max_length=50)
    payment_transaction_id = models.CharField(max_length=255, blank=True, null=True)
    paid_at = models.DateTimeField(blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    confirmed_at = models.DateTimeField(blank=True, null=True)
    shipped_at = models.DateTimeField(blank=True, null=True)
    delivered_at = models.DateTimeField(blank=True, null=True)
    cancelled_at = models.DateTimeField(blank=True, null=True)
    
    # IP and User Agent
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True, null=True)
    
    class Meta:
        db_table = 'orders'
        ordering = ['-created_at']
        verbose_name = _('Order')
        verbose_name_plural = _('Orders')
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['status']),
            models.Index(fields=['payment_status']),
            models.Index(fields=['order_number']),
        ]
    
    def __str__(self):
        return self.order_number
    
    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = self.generate_order_number()
        super().save(*args, **kwargs)
    
    def generate_order_number(self):
        """Generate unique order number"""
        import uuid
        from datetime import datetime
        timestamp = datetime.now().strftime('%Y%m%d')
        unique_id = str(uuid.uuid4().int)[:6]
        return f"ORD-{timestamp}-{unique_id}"
    
    @property
    def total_items(self):
        return self.items.aggregate(total=Sum('quantity'))['total'] or 0
    

class OrderItem(models.Model):
    """Individual items in an order"""
    
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items'
    )
    product = models.ForeignKey(
        'products.Product',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='order_items'
    )
    variant = models.ForeignKey(
        'products.ProductVariant',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='order_items'
    )
    # Product details at time of order
    product_name = models.CharField(max_length=255)
    product_sku = models.CharField(max_length=100, blank=True, null=True)
    variant_name = models.CharField(max_length=100, blank=True, null=True)
    
    # Pricing
    unit_price = models.DecimalField(max_digits=12, decimal_places=2)
    quantity = models.PositiveIntegerField()
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)
    tax_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00
    )
    total = models.DecimalField(max_digits=12, decimal_places=2)
    
    # Status
    fulfillment_status = models.CharField(
        max_length=20,
        choices=[
            ('pending', _('Pending')),
            ('processing', _('Processing')),
            ('shipped', _('Shipped')),
            ('delivered', _('Delivered')),
            ('cancelled', _('Cancelled')),
            ('returned', _('Returned')),
        ],
        default='pending'
    )
    
    # Tracking
    tracking_number = models.CharField(max_length=100, blank=True, null=True)
    shipped_at = models.DateTimeField(blank=True, null=True)
    delivered_at = models.DateTimeField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'order_items'
        verbose_name = _('Order Item')
        verbose_name_plural = _('Order Items')
    
    def __str__(self):
        return f"{self.product_name} x {self.quantity}"
    
    def save(self, *args, **kwargs):
        self.subtotal = self.unit_price * self.quantity
        self.total = self.subtotal + self.tax_amount
        super().save(*args, **kwargs)


class OrderStatusHistory(models.Model):
    """Track order status changes"""
    
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='status_history'
    )
    status = models.CharField(max_length=20)
    previous_status = models.CharField(max_length=20, blank=True, null=True)
    note = models.TextField(blank=True, null=True)
    
    # Who made the change
    changed_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='order_status_changes'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'order_status_history'
        ordering = ['-created_at']
        verbose_name = _('Order Status History')
        verbose_name_plural = _('Order Status Histories')
    
    def __str__(self):
        return f"{self.order.order_number} - {self.status}"


class Coupon(models.Model):
    """Discount coupons"""
    
    class DiscountType(models.TextChoices):
        PERCENTAGE = 'percentage', _('Percentage')
        FIXED_AMOUNT = 'fixed_amount', _('Fixed Amount')
        FREE_SHIPPING = 'free_shipping', _('Free Shipping')
    
    code = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True, null=True)
    
    # Discount
    discount_type = models.CharField(
        max_length=20,
        choices=DiscountType.choices
    )
    discount_value = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    max_discount_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        blank=True,
        null=True
    )
    
    # Limits
    minimum_order_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00
    )
    usage_limit = models.PositiveIntegerField(blank=True, null=True)
    usage_limit_per_user = models.PositiveIntegerField(default=1)
    
    # Validity
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    
    # Applicability
    applicable_categories = models.ManyToManyField(
        'products.ProductCategory',
        blank=True,
        related_name='coupons'
    )
    applicable_products = models.ManyToManyField(
        'products.Product',
        blank=True,
        related_name='coupons'
    )
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Usage tracking
    total_usage_count = models.PositiveIntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'coupons'
        verbose_name = _('Coupon')
        verbose_name_plural = _('Coupons')
    
    def __str__(self):
        return self.code


class CouponUsage(models.Model):
    """Track coupon usage"""
    
    coupon = models.ForeignKey(
        Coupon,
        on_delete=models.CASCADE,
        related_name='usages'
    )
    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='coupon_usages'
    )
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='coupon_usage'
    )
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2)
    used_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'coupon_usages'
        unique_together = ['coupon', 'order']
        verbose_name = _('Coupon Usage')
        verbose_name_plural = _('Coupon Usages')
    
    def __str__(self):
        return f"{self.coupon.code} - {self.user.email}"
