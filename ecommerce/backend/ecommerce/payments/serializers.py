from rest_framework import serializers
from .models import (
    PaymentTransaction, PaymentMethodConfig,
    Refund, Wallet, WalletTransaction
)


class PaymentTransactionSerializer(serializers.ModelSerializer):
    """Serializer for PaymentTransaction model"""
    order_number = serializers.CharField(source='order.order_number', read_only=True)
    
    class Meta:
        model = PaymentTransaction
        fields = [
            'id', 'order', 'order_number', 'transaction_id', 'gateway',
            'amount', 'currency', 'status', 'card_last_four', 'card_brand',
            'refund_amount', 'created_at', 'completed_at'
        ]
        read_only_fields = ['id', 'created_at', 'completed_at']


class PaymentMethodConfigSerializer(serializers.ModelSerializer):
    """Serializer for PaymentMethodConfig model"""
    
    class Meta:
        model = PaymentMethodConfig
        fields = [
            'id', 'method', 'display_name', 'description',
            'is_enabled', 'display_order', 'icon',
            'transaction_fee_percentage', 'transaction_fee_fixed'
        ]


class RefundSerializer(serializers.ModelSerializer):
    """Serializer for Refund model"""
    
    class Meta:
        model = Refund
        fields = [
            'id', 'order', 'order_item', 'payment_transaction',
            'refund_id', 'amount', 'currency', 'reason',
            'reason_description', 'status', 'requested_at',
            'processed_at', 'completed_at'
        ]
        read_only_fields = [
            'id', 'requested_at', 'processed_at', 'completed_at'
        ]


class WalletTransactionSerializer(serializers.ModelSerializer):
    """Serializer for WalletTransaction model"""
    
    class Meta:
        model = WalletTransaction
        fields = [
            'id', 'transaction_type', 'source', 'amount',
            'balance_after', 'reference_id', 'description', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class WalletSerializer(serializers.ModelSerializer):
    """Serializer for Wallet model"""
    transactions = WalletTransactionSerializer(many=True, read_only=True)
    
    class Meta:
        model = Wallet
        fields = [
            'id', 'balance', 'minimum_balance', 'maximum_balance',
            'is_active', 'transactions', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
