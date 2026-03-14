from rest_framework import serializers
from .models import (
    Cart, CartItem, Order, OrderItem,
    OrderStatusHistory, Coupon, CouponUsage
)


class CartItemSerializer(serializers.ModelSerializer):
    """Serializer for CartItem model"""
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_slug = serializers.CharField(source='product.slug', read_only=True)
    product_image = serializers.ImageField(source='product.featured_image', read_only=True)
    variant_name = serializers.CharField(source='variant.variant_name', read_only=True)
    subtotal = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    vendor_name = serializers.CharField(source='vendor.store_name', read_only=True)
    
    class Meta:
        model = CartItem
        fields = [
            'id', 'product', 'product_name', 'product_slug', 'product_image',
            'variant', 'variant_name', 'quantity', 'unit_price', 'subtotal',
            'vendor', 'vendor_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class CartSerializer(serializers.ModelSerializer):
    """Serializer for Cart model"""
    items = CartItemSerializer(many=True, read_only=True)
    item_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Cart
        fields = [
            'id', 'items', 'item_count', 'subtotal', 'discount_amount',
            'tax_amount', 'shipping_amount', 'total', 'coupon_code',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_item_count(self, obj):
        return sum(item.quantity for item in obj.items.all())


class AddToCartSerializer(serializers.Serializer):
    """Serializer for adding items to cart"""
    product_id = serializers.IntegerField(required=True)
    variant_id = serializers.IntegerField(required=False, allow_null=True)
    quantity = serializers.IntegerField(min_value=1, default=1)


class UpdateCartItemSerializer(serializers.Serializer):
    """Serializer for updating cart item quantity"""
    quantity = serializers.IntegerField(min_value=0)


class OrderItemSerializer(serializers.ModelSerializer):
    """Serializer for OrderItem model"""
    product_image = serializers.ImageField(source='product.featured_image', read_only=True)
    
    class Meta:
        model = OrderItem
        fields = [
            'id', 'product', 'product_name', 'product_sku',
            'variant_name', 'product_image', 'quantity',
            'unit_price', 'subtotal', 'tax_amount', 'total',
            'fulfillment_status', 'tracking_number',
            'shipped_at', 'delivered_at'
        ]


class OrderListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for order lists"""
    total_items = serializers.IntegerField(read_only=True)
    vendors = serializers.ListField(child=serializers.CharField(), read_only=True)
    
    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'total', 'status',
            'payment_status', 'payment_method', 'total_items',
            'vendors', 'created_at'
        ]


class OrderDetailSerializer(serializers.ModelSerializer):
    """Detailed serializer for Order model"""
    items = OrderItemSerializer(many=True, read_only=True)
    status_history = serializers.SerializerMethodField()
    
    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'subtotal', 'discount_amount',
            'tax_amount', 'shipping_amount', 'total',
            'status', 'payment_status', 'payment_method',
            'shipping_address', 'billing_address',
            'contact_email', 'contact_phone', 'customer_note',
            'coupon_code', 'coupon_discount',
            'payment_transaction_id', 'paid_at',
            'items', 'status_history',
            'created_at', 'confirmed_at', 'shipped_at',
            'delivered_at', 'cancelled_at'
        ]
    
    def get_status_history(self, obj):
        history = obj.status_history.all()[:10]
        return OrderStatusHistorySerializer(history, many=True).data


class OrderCreateSerializer(serializers.Serializer):
    """Serializer for creating a new order"""
    shipping_address_id = serializers.IntegerField(required=False, allow_null=True)
    billing_address_id = serializers.IntegerField(required=False, allow_null=True)
    payment_method = serializers.CharField(required=True)
    coupon_code = serializers.CharField(required=False, allow_blank=True)
    customer_note = serializers.CharField(required=False, allow_blank=True)
    fulfillment_type = serializers.ChoiceField(choices=[('shipping', 'Shipping'), ('pickup', 'Pickup')], default='shipping')
    pickup_store_id = serializers.IntegerField(required=False, allow_null=True)


class OrderStatusHistorySerializer(serializers.ModelSerializer):
    """Serializer for OrderStatusHistory model"""
    changed_by_name = serializers.CharField(source='changed_by.full_name', read_only=True)
    
    class Meta:
        model = OrderStatusHistory
        fields = [
            'id', 'status', 'previous_status', 'note',
            'changed_by_name', 'created_at'
        ]


class CouponSerializer(serializers.ModelSerializer):
    """Serializer for Coupon model"""
    is_valid = serializers.SerializerMethodField()
    
    class Meta:
        model = Coupon
        fields = [
            'id', 'code', 'description', 'discount_type',
            'discount_value', 'max_discount_amount',
            'minimum_order_amount', 'usage_limit',
            'usage_limit_per_user', 'start_date', 'end_date',
            'is_active', 'is_valid', 'total_usage_count'
        ]
    
    def get_is_valid(self, obj):
        from django.utils import timezone
        return (
            obj.is_active and
            obj.start_date <= timezone.now() and
            obj.end_date >= timezone.now()
        )


class CouponValidateSerializer(serializers.Serializer):
    """Serializer for validating a coupon"""
    code = serializers.CharField(required=True)
    cart_total = serializers.DecimalField(
        max_digits=12, decimal_places=2, required=True
    )


class CouponResponseSerializer(serializers.Serializer):
    """Serializer for coupon validation response"""
    valid = serializers.BooleanField()
    code = serializers.CharField(required=False)
    discount_type = serializers.CharField(required=False)
    discount_value = serializers.DecimalField(
        max_digits=12, decimal_places=2, required=False
    )
    discount_amount = serializers.DecimalField(
        max_digits=12, decimal_places=2, required=False
    )
    message = serializers.CharField(required=False)


class CheckoutSummarySerializer(serializers.Serializer):
    """Serializer for checkout summary"""
    cart = CartSerializer()
    shipping_address = serializers.DictField()
    billing_address = serializers.DictField()
    available_payment_methods = serializers.ListField()
    coupon_discount = serializers.DecimalField(
        max_digits=12, decimal_places=2, required=False
    )
    estimated_tax = serializers.DecimalField(
        max_digits=12, decimal_places=2
    )
    shipping_options = serializers.ListField()
    order_total = serializers.DecimalField(max_digits=12, decimal_places=2)
