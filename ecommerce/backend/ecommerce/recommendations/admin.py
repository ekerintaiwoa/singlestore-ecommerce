from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import (
    UserProductInteraction, ProductSimilarity,
    UserRecommendation, TrendingProduct,
    FrequentlyBoughtTogether, RecommendationModelConfig, ABTest
)


@admin.register(UserProductInteraction)
class UserProductInteractionAdmin(admin.ModelAdmin):
    list_display = [
        'user', 'product', 'interaction_type', 'value', 'created_at'
    ]
    list_filter = ['interaction_type', 'device_type', 'created_at']
    search_fields = ['user__email', 'product__name', 'value']
    autocomplete_fields = ['user', 'product']
    date_hierarchy = 'created_at'


@admin.register(ProductSimilarity)
class ProductSimilarityAdmin(admin.ModelAdmin):
    list_display = [
        'product_a', 'product_b', 'similarity_score', 'similarity_type'
    ]
    list_filter = ['similarity_type', 'created_at']
    search_fields = ['product_a__name', 'product_b__name']
    autocomplete_fields = ['product_a', 'product_b']
    ordering = ['-similarity_score']


@admin.register(UserRecommendation)
class UserRecommendationAdmin(admin.ModelAdmin):
    list_display = [
        'user', 'product', 'recommendation_type',
        'score', 'was_clicked', 'was_purchased', 'created_at'
    ]
    list_filter = [
        'recommendation_type', 'was_clicked',
        'was_purchased', 'was_dismissed', 'created_at'
    ]
    search_fields = ['user__email', 'product__name']
    autocomplete_fields = ['user', 'product']
    date_hierarchy = 'created_at'


@admin.register(TrendingProduct)
class TrendingProductAdmin(admin.ModelAdmin):
    list_display = [
        'product', 'period', 'period_date',
        'trending_score', 'rank', 'purchase_count'
    ]
    list_filter = ['period', 'period_date']
    search_fields = ['product__name']
    autocomplete_fields = ['product']
    ordering = ['-period_date', 'rank']
    date_hierarchy = 'period_date'


@admin.register(FrequentlyBoughtTogether)
class FrequentlyBoughtTogetherAdmin(admin.ModelAdmin):
    list_display = [
        'primary_product', 'related_product',
        'purchase_count', 'confidence_score'
    ]
    search_fields = [
        'primary_product__name', 'related_product__name'
    ]
    autocomplete_fields = ['primary_product', 'related_product']
    ordering = ['-confidence_score']


@admin.register(RecommendationModelConfig)
class RecommendationModelConfigAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'model_type', 'is_active',
        'is_default', 'last_trained_at', 'created_at'
    ]
    list_filter = ['model_type', 'is_active', 'is_default', 'created_at']
    search_fields = ['name']
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('name', 'model_type')
        }),
        (_('Configuration'), {
            'fields': ('config', 'feature_weights')
        }),
        (_('Performance Metrics'), {
            'fields': ('precision', 'recall', 'f1_score')
        }),
        (_('Status'), {
            'fields': ('is_active', 'is_default')
        }),
        (_('Training Info'), {
            'fields': ('last_trained_at', 'training_duration')
        }),
    )


@admin.register(ABTest)
class ABTestAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'variant_a_config', 'variant_b_config',
        'is_active', 'start_date', 'end_date'
    ]
    list_filter = ['is_active', 'start_date']
    search_fields = ['name', 'description']
    autocomplete_fields = ['variant_a_config', 'variant_b_config']
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('name', 'description')
        }),
        (_('Variants'), {
            'fields': (
                'variant_a_config', 'variant_b_config',
                'variant_a_percentage', 'variant_b_percentage'
            )
        }),
        (_('Status'), {
            'fields': ('is_active', 'start_date', 'end_date')
        }),
        (_('Results'), {
            'fields': (
                'variant_a_clicks', 'variant_b_clicks',
                'variant_a_conversions', 'variant_b_conversions'
            ),
            'classes': ('collapse',)
        }),
    )
