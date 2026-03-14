from django.db import models
from django.utils.translation import gettext_lazy as _


class UserProductInteraction(models.Model):
    """Track user interactions with products for recommendations"""
    
    class InteractionType(models.TextChoices):
        VIEW = 'view', _('View')
        CLICK = 'click', _('Click')
        ADD_TO_CART = 'add_to_cart', _('Add to Cart')
        REMOVE_FROM_CART = 'remove_from_cart', _('Remove from Cart')
        PURCHASE = 'purchase', _('Purchase')
        WISHLIST = 'wishlist', _('Add to Wishlist')
        RATE = 'rate', _('Rate')
        REVIEW = 'review', _('Review')
        SEARCH = 'search', _('Search')
    
    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='product_interactions'
    )
    product = models.ForeignKey(
        'products.Product',
        on_delete=models.CASCADE,
        related_name='user_interactions'
    )
    interaction_type = models.CharField(
        max_length=20,
        choices=InteractionType.choices
    )
    
    # Interaction value (e.g., rating value, search query)
    value = models.CharField(max_length=255, blank=True, null=True)
    
    # Context
    session_id = models.CharField(max_length=100, blank=True, null=True)
    source_page = models.URLField(blank=True, null=True)
    
    # Device info
    device_type = models.CharField(
        max_length=20,
        choices=[
            ('desktop', _('Desktop')),
            ('mobile', _('Mobile')),
            ('tablet', _('Tablet')),
        ],
        blank=True,
        null=True
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'user_product_interactions'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['product', 'interaction_type']),
            models.Index(fields=['interaction_type', '-created_at']),
        ]
        verbose_name = _('User Product Interaction')
        verbose_name_plural = _('User Product Interactions')
    
    def __str__(self):
        return f"{self.user.email} - {self.product.name} - {self.interaction_type}"


class ProductSimilarity(models.Model):
    """Pre-computed product similarities for recommendations"""
    
    product_a = models.ForeignKey(
        'products.Product',
        on_delete=models.CASCADE,
        related_name='similar_products_as_a'
    )
    product_b = models.ForeignKey(
        'products.Product',
        on_delete=models.CASCADE,
        related_name='similar_products_as_b'
    )
    
    # Similarity score (0-1)
    similarity_score = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        default=0.0000
    )
    
    # Similarity type
    similarity_type = models.CharField(
        max_length=20,
        choices=[
            ('content', _('Content-Based')),
            ('collaborative', _('Collaborative Filtering')),
            ('hybrid', _('Hybrid')),
        ],
        default='hybrid'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'product_similarities'
        unique_together = [['product_a', 'product_b', 'similarity_type']]
        ordering = ['-similarity_score']
        verbose_name = _('Product Similarity')
        verbose_name_plural = _('Product Similarities')
    
    def __str__(self):
        return f"{self.product_a.name} <-> {self.product_b.name}: {self.similarity_score}"


class UserRecommendation(models.Model):
    """Pre-computed recommendations for users"""
    
    class RecommendationType(models.TextChoices):
        PERSONALIZED = 'personalized', _('Personalized')
        TRENDING = 'trending', _('Trending'),
        NEW_ARRIVALS = 'new_arrivals', _('New Arrivals')
        FREQUENTLY_BOUGHT = 'frequently_bought', _('Frequently Bought Together')
        BASED_ON_VIEWS = 'based_on_views', _('Based on Your Views')
        SIMILAR_PRODUCTS = 'similar_products', _('Similar Products')
        CATEGORY_BASED = 'category_based', _('Based on Your Interests')
    
    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='recommendations'
    )
    product = models.ForeignKey(
        'products.Product',
        on_delete=models.CASCADE,
        related_name='user_recommendations'
    )
    
    recommendation_type = models.CharField(
        max_length=30,
        choices=RecommendationType.choices
    )
    
    # Score for ranking
    score = models.DecimalField(
        max_digits=10,
        decimal_places=4,
        default=0.0000
    )
    
    # Context for the recommendation
    context_data = models.JSONField(
        default=dict,
        blank=True,
        help_text="Additional context about why this was recommended"
    )
    
    # User feedback
    was_clicked = models.BooleanField(default=False)
    was_purchased = models.BooleanField(default=False)
    was_dismissed = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        db_table = 'user_recommendations'
        unique_together = [['user', 'product', 'recommendation_type']]
        ordering = ['-score']
        verbose_name = _('User Recommendation')
        verbose_name_plural = _('User Recommendations')
    
    def __str__(self):
        return f"{self.user.email} - {self.product.name} - {self.recommendation_type}"


class TrendingProduct(models.Model):
    """Track trending products"""
    
    product = models.ForeignKey(
        'products.Product',
        on_delete=models.CASCADE,
        related_name='trending_records'
    )
    
    # Time period
    period = models.CharField(
        max_length=20,
        choices=[
            ('daily', _('Daily')),
            ('weekly', _('Weekly')),
            ('monthly', _('Monthly')),
        ]
    )
    period_date = models.DateField()
    
    # Metrics
    view_count = models.PositiveIntegerField(default=0)
    cart_add_count = models.PositiveIntegerField(default=0)
    purchase_count = models.PositiveIntegerField(default=0)
    wishlist_count = models.PositiveIntegerField(default=0)
    
    # Trending score
    trending_score = models.DecimalField(
        max_digits=10,
        decimal_places=4,
        default=0.0000
    )
    
    # Rank
    rank = models.PositiveIntegerField(default=0)
    
    class Meta:
        db_table = 'trending_products'
        unique_together = [['product', 'period', 'period_date']]
        ordering = ['-period_date', 'rank']
        verbose_name = _('Trending Product')
        verbose_name_plural = _('Trending Products')
    
    def __str__(self):
        return f"{self.product.name} - {self.period} - Rank: {self.rank}"


class FrequentlyBoughtTogether(models.Model):
    """Products frequently bought together"""
    
    primary_product = models.ForeignKey(
        'products.Product',
        on_delete=models.CASCADE,
        related_name='frequently_bought_with'
    )
    related_product = models.ForeignKey(
        'products.Product',
        on_delete=models.CASCADE,
        related_name='frequently_bought_as_related'
    )
    
    # Statistics
    purchase_count = models.PositiveIntegerField(default=0)
    confidence_score = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        default=0.0000
    )
    
    # Time period
    calculated_from = models.DateField()
    calculated_to = models.DateField()
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'frequently_bought_together'
        unique_together = [['primary_product', 'related_product']]
        ordering = ['-confidence_score']
        verbose_name = _('Frequently Bought Together')
        verbose_name_plural = _('Frequently Bought Together')
    
    def __str__(self):
        return f"{self.primary_product.name} -> {self.related_product.name}"


class RecommendationModelConfig(models.Model):
    """Configuration for ML recommendation models"""
    
    class ModelType(models.TextChoices):
        COLLABORATIVE_FILTERING = 'cf', _('Collaborative Filtering')
        CONTENT_BASED = 'cb', _('Content-Based')
        HYBRID = 'hybrid', _('Hybrid')
        DEEP_LEARNING = 'dl', _('Deep Learning')
    
    name = models.CharField(max_length=100)
    model_type = models.CharField(
        max_length=20,
        choices=ModelType.choices
    )
    
    # Model configuration
    config = models.JSONField(
        default=dict,
        help_text="Model hyperparameters and settings"
    )
    
    # Feature weights
    feature_weights = models.JSONField(
        default=dict,
        help_text="Weights for different features in the model"
    )
    
    # Performance metrics
    precision = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        blank=True,
        null=True
    )
    recall = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        blank=True,
        null=True
    )
    f1_score = models.DecimalField(
        max_digits=5,
        decimal_places=4,
        blank=True,
        null=True
    )
    
    # Status
    is_active = models.BooleanField(default=True)
    is_default = models.BooleanField(default=False)
    
    # Training info
    last_trained_at = models.DateTimeField(blank=True, null=True)
    training_duration = models.DurationField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'recommendation_model_configs'
        verbose_name = _('Recommendation Model Config')
        verbose_name_plural = _('Recommendation Model Configs')
    
    def __str__(self):
        return f"{self.name} - {self.model_type}"
    
    def save(self, *args, **kwargs):
        if self.is_default:
            RecommendationModelConfig.objects.filter(
                is_default=True
            ).update(is_default=False)
        super().save(*args, **kwargs)


class ABTest(models.Model):
    """A/B tests for recommendation algorithms"""
    
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    
    # Test variants
    variant_a_config = models.ForeignKey(
        RecommendationModelConfig,
        on_delete=models.CASCADE,
        related_name='ab_tests_as_a'
    )
    variant_b_config = models.ForeignKey(
        RecommendationModelConfig,
        on_delete=models.CASCADE,
        related_name='ab_tests_as_b'
    )
    
    # Traffic split
    variant_a_percentage = models.PositiveSmallIntegerField(default=50)
    variant_b_percentage = models.PositiveSmallIntegerField(default=50)
    
    # Status
    is_active = models.BooleanField(default=True)
    start_date = models.DateTimeField()
    end_date = models.DateTimeField(blank=True, null=True)
    
    # Results
    variant_a_clicks = models.PositiveIntegerField(default=0)
    variant_b_clicks = models.PositiveIntegerField(default=0)
    variant_a_conversions = models.PositiveIntegerField(default=0)
    variant_b_conversions = models.PositiveIntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'ab_tests'
        verbose_name = _('A/B Test')
        verbose_name_plural = _('A/B Tests')
    
    def __str__(self):
        return self.name
