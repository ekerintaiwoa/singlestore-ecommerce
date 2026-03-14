from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import (
    PaymentTransaction, PaymentMethodConfig,
    Refund, Wallet, WalletTransaction
)


@admin.register(PaymentTransaction)
class PaymentTransactionAdmin(admin.ModelAdmin):
    list_display = [
        'transaction_id', 'order', 'gateway',
        'amount', 'currency', 'status', 'created_at'
    ]
    list_filter = ['gateway', 'status', 'created_at']
    search_fields = [
        'transaction_id', 'order__order_number',
        'card_last_four', 'error_message'
    ]
    autocomplete_fields = ['order']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        (_('Transaction Details'), {
            'fields': ('order', 'transaction_id', 'gateway')
        }),
        (_('Amount'), {
            'fields': ('amount', 'currency')
        }),
        (_('Status'), {
            'fields': ('status', 'error_message')
        }),
        (_('Card Details'), {
            'fields': ('card_last_four', 'card_brand')
        }),
        (_('Refund'), {
            'fields': ('refund_amount', 'refund_reason', 'refunded_at')
        }),
        (_('Gateway Response'), {
            'fields': ('gateway_response',),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at', 'completed_at']


@admin.register(PaymentMethodConfig)
class PaymentMethodConfigAdmin(admin.ModelAdmin):
    list_display = [
        'display_name', 'method', 'is_enabled',
        'display_order', 'transaction_fee_percentage'
    ]
    list_filter = ['is_enabled', 'method']
    search_fields = ['display_name', 'description']
    ordering = ['display_order']


@admin.register(Refund)
class RefundAdmin(admin.ModelAdmin):
    list_display = [
        'refund_id', 'order', 'amount',
        'reason', 'status', 'requested_at'
    ]
    list_filter = ['status', 'reason', 'requested_at']
    search_fields = [
        'refund_id', 'order__order_number', 'reason_description'
    ]
    autocomplete_fields = ['order', 'order_item', 'payment_transaction', 'processed_by']
    date_hierarchy = 'requested_at'
    
    actions = ['process_refunds', 'complete_refunds']
    
    @admin.action(description=_('Process selected refunds'))
    def process_refunds(self, request, queryset):
        from django.utils import timezone
        queryset.filter(status='pending').update(
            status='processing',
            processed_at=timezone.now()
        )
    
    @admin.action(description=_('Complete selected refunds'))
    def complete_refunds(self, request, queryset):
        from django.utils import timezone
        queryset.filter(status='processing').update(
            status='completed',
            completed_at=timezone.now()
        )


class WalletTransactionInline(admin.TabularInline):
    model = WalletTransaction
    extra = 0
    readonly_fields = ['created_at']


@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = [
        'user', 'balance', 'minimum_balance',
        'maximum_balance', 'is_active', 'created_at'
    ]
    search_fields = ['user__email']
    autocomplete_fields = ['user']
    inlines = [WalletTransactionInline]


@admin.register(WalletTransaction)
class WalletTransactionAdmin(admin.ModelAdmin):
    list_display = [
        'wallet', 'transaction_type', 'source',
        'amount', 'balance_after', 'created_at'
    ]
    list_filter = ['transaction_type', 'source', 'created_at']
    search_fields = [
        'wallet__user__email', 'reference_id', 'description'
    ]
    autocomplete_fields = ['wallet']
    date_hierarchy = 'created_at'
