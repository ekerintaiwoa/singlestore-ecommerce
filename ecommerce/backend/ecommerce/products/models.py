from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils.text import slugify


class ProductCategory(models.Model):
    """Categories for products"""
    
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True, null=True)
    
    # Hierarchy
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name='children'
    )
    
    # Media
    image = models.ImageField(upload_to='product_categories/', blank=True, null=True)
    icon = models.ImageField(upload_to='product_categories/', blank=True, null=True)
    
    # Display settings
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)
    
    # SEO
    meta_title = models.CharField(max_length=200, blank=True, null=True)
    meta_description = models.TextField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'product_categories'
        ordering = ['display_order', 'name']
        verbose_name = _('Product Category')
        verbose_name_plural = _('Product Categories')
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Product(models.Model):
    """Product model for the store"""
    
    class ProductStatus(models.TextChoices):
        DRAFT = 'draft', _('Draft')
        PENDING = 'pending', _('Pending Approval')
        ACTIVE = 'active', _('Active')
        OUT_OF_STOCK = 'out_of_stock', _('Out of Stock')
        INACTIVE = 'inactive', _('Inactive')
        DISCONTINUED = 'discontinued', _('Discontinued')
    
    class ProductType(models.TextChoices):
        PHYSICAL = 'physical', _('Physical Product')
        DIGITAL = 'digital', _('Digital Product')
        SERVICE = 'service', _('Service')
        FOOD = 'food', _('Food Item')
    
    # Relationships
    category = models.ForeignKey(
        ProductCategory,
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='products'
    )
    
    # Basic Information
    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True)
    sku = models.CharField(max_length=100, blank=True, null=True)
    description = models.TextField()
    short_description = models.CharField(max_length=500, blank=True, null=True)
    
    # Product Type
    product_type = models.CharField(
        max_length=20,
        choices=ProductType.choices,
        default=ProductType.PHYSICAL
    )
    
    # Pricing
    price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    compare_at_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        blank=True,
        null=True,
        validators=[MinValueValidator(0)]
    )
    cost_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        blank=True,
        null=True,
        validators=[MinValueValidator(0)]
    )
    
    # Inventory
    stock_quantity = models.PositiveIntegerField(default=0)
    stock_status = models.CharField(
        max_length=20,
        choices=[
            ('in_stock', _('In Stock')),
            ('out_of_stock', _('Out of Stock')),
            ('backorder', _('Backorder')),
        ],
        default='in_stock'
    )
    low_stock_threshold = models.PositiveIntegerField(default=5)
    
    # Variants
    has_variants = models.BooleanField(default=False)
    
    # Media
    featured_image = models.ImageField(
        upload_to='products/',
        blank=True,
        null=True
    )
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=ProductStatus.choices,
        default=ProductStatus.DRAFT
    )
    
    # Features
    is_featured = models.BooleanField(default=False)
    is_bestseller = models.BooleanField(default=False)
    
    # Shipping
    weight = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Weight in kg"
    )
    dimensions = models.JSONField(
        default=dict,
        blank=True,
        help_text="Dimensions in cm: {'length': 10, 'width': 10, 'height': 10}"
    )
    
    # SEO
    meta_title = models.CharField(max_length=200, blank=True, null=True)
    meta_description = models.TextField(blank=True, null=True)
    tags = models.JSONField(default=list, blank=True)
    
    # Ratings and Reviews
    rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(0), MaxValueValidator(5)]
    )
    total_reviews = models.PositiveIntegerField(default=0)
    total_sales = models.PositiveIntegerField(default=0)
    
    # Views and Engagement
    view_count = models.PositiveIntegerField(default=0)
    wishlist_count = models.PositiveIntegerField(default=0)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        db_table = 'products'
        ordering = ['-created_at']
        verbose_name = _('Product')
        verbose_name_plural = _('Products')
        indexes = [
            models.Index(fields=['category', 'status']),
            models.Index(fields=['-rating']),
            models.Index(fields=['-total_sales']),
            models.Index(fields=['-created_at']),
        ]
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name)
            slug = base_slug
            counter = 1
            while Product.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)
    
    @property
    def discount_percentage(self):
        if self.compare_at_price and self.compare_at_price > self.price:
            return round(
                ((self.compare_at_price - self.price) / self.compare_at_price) * 100,
                2
            )
        return 0
    
    @property
    def is_on_sale(self):
        return self.compare_at_price and self.compare_at_price > self.price
    
    @property
    def is_low_stock(self):
        return self.stock_quantity <= self.low_stock_threshold
    
    def update_rating(self):
        """Update product rating based on reviews"""
        reviews = self.reviews.filter(is_approved=True)
        if reviews.exists():
            self.rating = reviews.aggregate(
                avg_rating=models.Avg('rating')
            )['avg_rating'] or 0
            self.total_reviews = reviews.count()
            self.save(update_fields=['rating', 'total_reviews'])


class ProductImage(models.Model):
    """Additional images for products"""
    
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='images'
    )
    image = models.ImageField(upload_to='products/gallery/')
    alt_text = models.CharField(max_length=255, blank=True, null=True)
    display_order = models.PositiveIntegerField(default=0)
    is_primary = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'product_images'
        ordering = ['display_order']
        verbose_name = _('Product Image')
        verbose_name_plural = _('Product Images')
    
    def __str__(self):
        return f"{self.product.name} - Image {self.display_order}"


class ProductVariant(models.Model):
    """Product variants (e.g., size, color options)"""
    
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='variants'
    )
    
    # Variant options
    variant_name = models.CharField(max_length=100)
    sku = models.CharField(max_length=100, blank=True, null=True)
    
    # Pricing override
    price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        blank=True,
        null=True,
        validators=[MinValueValidator(0)]
    )
    
    # Inventory
    stock_quantity = models.PositiveIntegerField(default=0)
    
    # Attributes (e.g., {"color": "red", "size": "large"})
    attributes = models.JSONField(default=dict)
    
    # Media
    image = models.ImageField(
        upload_to='products/variants/',
        blank=True,
        null=True
    )
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'product_variants'
        verbose_name = _('Product Variant')
        verbose_name_plural = _('Product Variants')
    
    def __str__(self):
        return f"{self.product.name} - {self.variant_name}"
    
    @property
    def final_price(self):
        return self.price if self.price else self.product.price


class ProductReview(models.Model):
    """Product reviews and ratings"""
    
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='reviews'
    )
    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='product_reviews'
    )
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    title = models.CharField(max_length=200, blank=True, null=True)
    comment = models.TextField()
    
    # Review photos
    images = models.JSONField(default=list, blank=True)
    
    # Verified purchase
    is_verified_purchase = models.BooleanField(default=False)
    
    # Moderation
    is_approved = models.BooleanField(default=True)
    
    # Helpful votes
    helpful_count = models.PositiveIntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'product_reviews'
        unique_together = ['product', 'user']
        ordering = ['-created_at']
        verbose_name = _('Product Review')
        verbose_name_plural = _('Product Reviews')
    
    def __str__(self):
        return f"{self.user.email} - {self.product.name} - {self.rating}"
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        self.product.update_rating()


class ProductAttribute(models.Model):
    """Product attributes/ specifications"""
    
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='attributes'
    )
    name = models.CharField(max_length=100)
    value = models.CharField(max_length=255)
    display_order = models.PositiveIntegerField(default=0)
    
    class Meta:
        db_table = 'product_attributes'
        ordering = ['display_order']
        verbose_name = _('Product Attribute')
        verbose_name_plural = _('Product Attributes')
    
    def __str__(self):
        return f"{self.product.name} - {self.name}"


class Wishlist(models.Model):
    """User wishlist for products"""
    
    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='wishlist_items'
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='wishlisted_by'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'wishlists'
        unique_together = ['user', 'product']
        verbose_name = _('Wishlist Item')
        verbose_name_plural = _('Wishlist Items')
    
    def __str__(self):
        return f"{self.user.email} - {self.product.name}"
    
    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new:
            self.product.wishlist_count += 1
            self.product.save(update_fields=['wishlist_count'])
    
    def delete(self, *args, **kwargs):
        self.product.wishlist_count = max(0, self.product.wishlist_count - 1)
        self.product.save(update_fields=['wishlist_count'])
        super().delete(*args, **kwargs)


class ProductView(models.Model):
    """Track product views for analytics and recommendations"""
    
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='view_records'
    )
    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name='product_views'
    )
    session_id = models.CharField(max_length=100, blank=True, null=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True, null=True)
    viewed_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'product_views'
        ordering = ['-viewed_at']
        verbose_name = _('Product View')
        verbose_name_plural = _('Product Views')
    
    def __str__(self):
        return f"{self.product.name} - {self.viewed_at}"
