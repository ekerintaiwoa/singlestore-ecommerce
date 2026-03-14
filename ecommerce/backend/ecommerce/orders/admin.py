from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import (
    Cart, CartItem, Order, OrderItem,
    OrderStatusHistory, Coupon, CouponUsage
)


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    autocomplete_fields = ['product', 'variant']
    readonly_fields = ['subtotal']


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ['user', 'subtotal', 'total', 'item_count', 'updated_at']
    search_fields = ['user__email']
    autocomplete_fields = ['user']
    inlines = [CartItemInline]
    
    @admin.display(description=_('Items'))
    def item_count(self, obj):
        return obj.items.count()


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = [
        'cart', 'product', 'variant',
        'quantity', 'unit_price', 'subtotal'
    ]
    search_fields = [
        'cart__user__email', 'product__name'
    ]
    autocomplete_fields = ['cart', 'product', 'variant']
    list_filter = ['created_at']


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    autocomplete_fields = ['product', 'variant']
    readonly_fields = ['subtotal', 'total']


class OrderStatusHistoryInline(admin.TabularInline):
    model = OrderStatusHistory
    extra = 0
    readonly_fields = ['created_at']
    autocomplete_fields = ['changed_by']


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = [
        'order_number', 'user', 'total',
        'status', 'payment_status', 'payment_method',
        'created_at'
    ]
    list_filter = [
        'status', 'payment_status', 'payment_method', 'created_at'
    ]
    search_fields = [
        'order_number', 'user__email', 'contact_email', 'contact_phone'
    ]
    autocomplete_fields = ['user']
    inlines = [OrderItemInline, OrderStatusHistoryInline]
    date_hierarchy = 'created_at'
    
    fieldsets = (
        (_('Order Information'), {
            'fields': ('order_number', 'user')
        }),
        (_('Totals'), {
            'fields': (
                'subtotal', 'discount_amount', 'tax_amount',
                'shipping_amount', 'total'
            )
        }),
        (_('Status'), {
            'fields': ('status', 'payment_status')
        }),
        (_('Addresses'), {
            'fields': ('shipping_address', 'billing_address')
        }),
        (_('Contact'), {
            'fields': ('contact_email', 'contact_phone')
        }),
        (_('Notes'), {
            'fields': ('customer_note', 'internal_note')
        }),
        (_('Coupon'), {
            'fields': ('coupon_code', 'coupon_discount')
        }),
        (_('Payment'), {
            'fields': ('payment_method', 'payment_transaction_id', 'paid_at')
        }),
        (_('Timestamps'), {
            'fields': (
                'created_at', 'updated_at', 'confirmed_at',
                'shipped_at', 'delivered_at', 'cancelled_at'
            ),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = [
        'order_number', 'created_at', 'updated_at',
        'confirmed_at', 'shipped_at', 'delivered_at', 'cancelled_at'
    ]
    
    actions = [
        'confirm_orders', 'mark_as_processing',
        'mark_as_shipped', 'mark_as_delivered', 'cancel_orders'
    ]
    
    @admin.action(description=_('Confirm selected orders'))
    def confirm_orders(self, request, queryset):
        from django.utils import timezone
        queryset.filter(status='pending').update(
            status='confirmed',
            confirmed_at=timezone.now()
        )
    
    @admin.action(description=_('Mark as processing'))
    def mark_as_processing(self, request, queryset):
        queryset.filter(status='confirmed').update(status='processing')
    
    @admin.action(description=_('Mark as shipped'))
    def mark_as_shipped(self, request, queryset):
        from django.utils import timezone
        queryset.filter(status='processing').update(
            status='shipped',
            shipped_at=timezone.now()
        )
    
    @admin.action(description=_('Mark as delivered'))
    def mark_as_delivered(self, request, queryset):
        from django.utils import timezone
        queryset.filter(status='shipped').update(
            status='delivered',
            delivered_at=timezone.now()
        )
    
    @admin.action(description=_('Cancel selected orders'))
    def cancel_orders(self, request, queryset):
        from django.utils import timezone
        queryset.exclude(status__in=['delivered', 'cancelled']).update(
            status='cancelled',
            cancelled_at=timezone.now()
        )


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = [
        'order', 'product_name',
        'quantity', 'unit_price', 'total', 'fulfillment_status'
    ]
    list_filter = ['fulfillment_status', 'created_at']
    search_fields = [
        'order__order_number', 'product_name'
    ]
    autocomplete_fields = ['order', 'product', 'variant']
    actions = ['mark_as_shipped', 'mark_as_delivered']
    
    @admin.action(description=_('Mark as shipped'))
    def mark_as_shipped(self, request, queryset):
        from django.utils import timezone
        queryset.update(
            fulfillment_status='shipped',
            shipped_at=timezone.now()
        )
    
    @admin.action(description=_('Mark as delivered'))
    def mark_as_delivered(self, request, queryset):
        from django.utils import timezone
        queryset.update(
            fulfillment_status='delivered',
            delivered_at=timezone.now()
        )


@admin.register(OrderStatusHistory)
class OrderStatusHistoryAdmin(admin.ModelAdmin):
    list_display = [
        'order', 'status', 'previous_status', 'changed_by', 'created_at'
    ]
    list_filter = ['status', 'created_at']
    search_fields = ['order__order_number', 'note']
    autocomplete_fields = ['order', 'changed_by']
    date_hierarchy = 'created_at'


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = [
        'code', 'discount_type', 'discount_value',
        'usage_limit', 'total_usage_count',
        'is_active', 'start_date', 'end_date'
    ]
    list_filter = ['discount_type', 'is_active', 'start_date', 'end_date']
    search_fields = ['code', 'description']
    filter_horizontal = ['applicable_categories', 'applicable_products']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        (_('Basic Information'), {
            'fields': ('code', 'description')
        }),
        (_('Discount'), {
            'fields': (
                'discount_type', 'discount_value', 'max_discount_amount'
            )
        }),
        (_('Limits'), {
            'fields': (
                'minimum_order_amount', 'usage_limit', 'usage_limit_per_user'
            )
        }),
        (_('Validity'), {
            'fields': ('start_date', 'end_date')
        }),
        (_('Applicability'), {
            'fields': (
                'applicable_categories', 'applicable_products'
            )
        }),
        (_('Status'), {
            'fields': ('is_active', 'total_usage_count')
        }),
    )
    
    readonly_fields = ['total_usage_count']


@admin.register(CouponUsage)
class CouponUsageAdmin(admin.ModelAdmin):
    list_display = ['coupon', 'user', 'order', 'discount_amount', 'used_at']
    search_fields = [
        'coupon__code', 'user__email', 'order__order_number'
    ]
    autocomplete_fields = ['coupon', 'user', 'order']
    date_hierarchy = 'used_at'
