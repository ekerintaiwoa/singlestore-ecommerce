from rest_framework import serializers
from .models import (
    ProductCategory, Product, ProductImage,
    ProductVariant, ProductReview, ProductAttribute,
    Wishlist, ProductView
)


class ProductCategorySerializer(serializers.ModelSerializer):
    """Serializer for ProductCategory model"""
    children = serializers.SerializerMethodField()
    
    class Meta:
        model = ProductCategory
        fields = [
            'id', 'name', 'slug', 'description',
            'parent', 'image', 'icon', 'is_active',
            'display_order', 'children'
        ]
    
    def get_children(self, obj):
        if obj.children.exists():
            return ProductCategorySerializer(
                obj.children.filter(is_active=True),
                many=True
            ).data
        return []


class ProductCategoryListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for category lists"""
    
    class Meta:
        model = ProductCategory
        fields = ['id', 'name', 'slug', 'image', 'icon']


class ProductImageSerializer(serializers.ModelSerializer):
    """Serializer for ProductImage model"""
    
    class Meta:
        model = ProductImage
        fields = ['id', 'image', 'alt_text', 'display_order', 'is_primary']


class ProductVariantSerializer(serializers.ModelSerializer):
    """Serializer for ProductVariant model"""
    final_price = serializers.DecimalField(
        max_digits=12, decimal_places=2, read_only=True
    )
    
    class Meta:
        model = ProductVariant
        fields = [
            'id', 'variant_name', 'sku', 'price',
            'final_price', 'stock_quantity', 'attributes',
            'image', 'is_active'
        ]


class ProductAttributeSerializer(serializers.ModelSerializer):
    """Serializer for ProductAttribute model"""
    
    class Meta:
        model = ProductAttribute
        fields = ['id', 'name', 'value', 'display_order']


class ProductReviewSerializer(serializers.ModelSerializer):
    """Serializer for ProductReview model"""
    user_name = serializers.CharField(source='user.full_name', read_only=True)
    user_image = serializers.ImageField(source='user.profile_image', read_only=True)
    
    class Meta:
        model = ProductReview
        fields = [
            'id', 'user', 'user_name', 'user_image',
            'rating', 'title', 'comment', 'images',
            'is_verified_purchase', 'is_approved',
            'helpful_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'user', 'is_approved']


class ProductListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for product lists"""
    category_name = serializers.CharField(source='category.name', read_only=True)
    discount_percentage = serializers.DecimalField(
        max_digits=5, decimal_places=2, read_only=True
    )
    is_on_sale = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'sku',
            'category_name', 'price', 'compare_at_price',
            'discount_percentage', 'is_on_sale',
            'featured_image', 'rating', 'total_reviews',
            'stock_status', 'is_featured', 'is_bestseller'
        ]


class ProductDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for Product model"""
    category = ProductCategoryListSerializer(read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    variants = ProductVariantSerializer(many=True, read_only=True)
    attributes = ProductAttributeSerializer(many=True, read_only=True)
    reviews = ProductReviewSerializer(many=True, read_only=True)
    discount_percentage = serializers.DecimalField(
        max_digits=5, decimal_places=2, read_only=True
    )
    is_on_sale = serializers.BooleanField(read_only=True)
    is_in_wishlist = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'sku', 'description', 'short_description',
            'product_type', 'category', 'price', 'compare_at_price',
            'discount_percentage', 'is_on_sale', 'cost_price',
            'stock_quantity', 'stock_status', 'low_stock_threshold',
            'has_variants', 'featured_image', 'images', 'variants',
            'attributes', 'status', 'is_featured', 'is_bestseller',
            'weight', 'dimensions', 'meta_title', 'meta_description', 'tags',
            'rating', 'total_reviews', 'total_sales', 'view_count',
            'reviews', 'is_in_wishlist', 'created_at', 'updated_at'
        ]
    
    def get_is_in_wishlist(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.wishlisted_by.filter(user=request.user).exists()
        return False


class ProductCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a new product"""
    
    class Meta:
        model = Product
        fields = [
            'name', 'description', 'short_description', 'sku',
            'category', 'product_type', 'price', 'compare_at_price',
            'cost_price', 'stock_quantity', 'stock_status',
            'low_stock_threshold', 'has_variants', 'featured_image',
            'status', 'is_featured', 'weight', 'dimensions',
            'meta_title', 'meta_description', 'tags'
        ]
    
    def create(self, validated_data):
        return super().create(validated_data)


class ProductUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating product information"""
    
    class Meta:
        model = Product
        fields = [
            'name', 'description', 'short_description', 'sku',
            'category', 'price', 'compare_at_price', 'cost_price',
            'stock_quantity', 'stock_status', 'low_stock_threshold',
            'featured_image', 'status', 'is_featured', 'is_bestseller',
            'weight', 'dimensions', 'meta_title', 'meta_description', 'tags'
        ]


class WishlistSerializer(serializers.ModelSerializer):
    """Serializer for Wishlist model"""
    product = ProductListSerializer(read_only=True)
    
    class Meta:
        model = Wishlist
        fields = ['id', 'product', 'created_at']
        read_only_fields = ['id', 'created_at']


class WishlistCreateSerializer(serializers.ModelSerializer):
    """Serializer for adding to wishlist"""
    
    class Meta:
        model = Wishlist
        fields = ['product']


class ProductViewSerializer(serializers.ModelSerializer):
    """Serializer for ProductView model"""
    
    class Meta:
        model = ProductView
        fields = ['id', 'product', 'viewed_at']
        read_only_fields = ['id', 'viewed_at']


class ProductSearchSerializer(serializers.ModelSerializer):
    """Serializer for product search results"""
    category_name = serializers.CharField(source='category.name', read_only=True)
    
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug',
            'category_name', 'price', 'compare_at_price',
            'featured_image', 'rating', 'stock_status'
        ]


class FeaturedProductSerializer(serializers.ModelSerializer):
    """Serializer for featured products"""
    discount_percentage = serializers.DecimalField(
        max_digits=5, decimal_places=2, read_only=True
    )
    
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug',
            'price', 'compare_at_price', 'discount_percentage',
            'featured_image', 'rating', 'total_reviews'
        ]
