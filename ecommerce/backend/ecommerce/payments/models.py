from django.db import models
from django.utils.translation import gettext_lazy as _


class PaymentTransaction(models.Model):
    """Payment transactions for orders"""
    
    class PaymentStatus(models.TextChoices):
        PENDING = 'pending', _('Pending')
        PROCESSING = 'processing', _('Processing')
        COMPLETED = 'completed', _('Completed')
        FAILED = 'failed', _('Failed')
        REFUNDED = 'refunded', _('Refunded')
        CANCELLED = 'cancelled', _('Cancelled')
    
    class PaymentGateway(models.TextChoices):
        STRIPE = 'stripe', _('Stripe')
        PAYPAL = 'paypal', _('PayPal')
        CASH_ON_DELIVERY = 'cod', _('Cash on Delivery')
        BANK_TRANSFER = 'bank_transfer', _('Bank Transfer')
    
    # Order reference
    order = models.ForeignKey(
        'orders.Order',
        on_delete=models.CASCADE,
        related_name='payment_transactions'
    )
    
    # Transaction details
    transaction_id = models.CharField(max_length=255, unique=True)
    gateway = models.CharField(
        max_length=20,
        choices=PaymentGateway.choices
    )
    
    # Amounts
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, default='EUR')
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING
    )
    
    # Gateway response
    gateway_response = models.JSONField(default=dict, blank=True)
    error_message = models.TextField(blank=True, null=True)
    
    # Card details (masked)
    card_last_four = models.CharField(max_length=4, blank=True, null=True)
    card_brand = models.CharField(max_length=50, blank=True, null=True)
    
    # Refund details
    refund_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00
    )
    refund_reason = models.TextField(blank=True, null=True)
    refunded_at = models.DateTimeField(blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        db_table = 'payment_transactions'
        ordering = ['-created_at']
        verbose_name = _('Payment Transaction')
        verbose_name_plural = _('Payment Transactions')
    
    def __str__(self):
        return f"{self.transaction_id} - {self.amount} - {self.status}"


class PaymentMethodConfig(models.Model):
    """Configuration for payment methods"""
    
    class PaymentMethod(models.TextChoices):
        STRIPE = 'stripe', _('Stripe')
        PAYPAL = 'paypal', _('PayPal')
        CASH_ON_DELIVERY = 'cod', _('Cash on Delivery')
        BANK_TRANSFER = 'bank_transfer', _('Bank Transfer')
    
    method = models.CharField(
        max_length=20,
        choices=PaymentMethod.choices,
        unique=True
    )
    
    # Configuration
    is_enabled = models.BooleanField(default=True)
    display_name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    
    # Gateway credentials (encrypted in production)
    config = models.JSONField(default=dict, blank=True)
    
    # Display settings
    display_order = models.PositiveIntegerField(default=0)
    icon = models.ImageField(upload_to='payment_icons/', blank=True, null=True)
    
    # Fees
    transaction_fee_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0.00
    )
    transaction_fee_fixed = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'payment_method_configs'
        ordering = ['display_order']
        verbose_name = _('Payment Method Config')
        verbose_name_plural = _('Payment Method Configs')
    
    def __str__(self):
        return self.display_name


class Refund(models.Model):
    """Refund records"""
    
    class RefundStatus(models.TextChoices):
        PENDING = 'pending', _('Pending')
        PROCESSING = 'processing', _('Processing')
        COMPLETED = 'completed', _('Completed')
        FAILED = 'failed', _('Failed')
        CANCELLED = 'cancelled', _('Cancelled')
    
    class RefundReason(models.TextChoices):
        CUSTOMER_REQUEST = 'customer_request', _('Customer Request')
        PRODUCT_DEFECTIVE = 'product_defective', _('Product Defective')
        WRONG_ITEM = 'wrong_item', _('Wrong Item Received')
        NOT_AS_DESCRIBED = 'not_as_described', _('Not as Described')
        LATE_DELIVERY = 'late_delivery', _('Late Delivery')
        OTHER = 'other', _('Other')
    
    # References
    order = models.ForeignKey(
        'orders.Order',
        on_delete=models.CASCADE,
        related_name='refunds'
    )
    order_item = models.ForeignKey(
        'orders.OrderItem',
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name='refunds'
    )
    payment_transaction = models.ForeignKey(
        PaymentTransaction,
        on_delete=models.CASCADE,
        related_name='refunds'
    )
    
    # Refund details
    refund_id = models.CharField(max_length=255, unique=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, default='EUR')
    
    # Reason
    reason = models.CharField(
        max_length=30,
        choices=RefundReason.choices
    )
    reason_description = models.TextField(blank=True, null=True)
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=RefundStatus.choices,
        default=RefundStatus.PENDING
    )
    
    # Gateway response
    gateway_response = models.JSONField(default=dict, blank=True)
    
    # Timestamps
    requested_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(blank=True, null=True)
    completed_at = models.DateTimeField(blank=True, null=True)
    
    # Processed by
    processed_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name='processed_refunds'
    )
    
    class Meta:
        db_table = 'refunds'
        ordering = ['-requested_at']
        verbose_name = _('Refund')
        verbose_name_plural = _('Refunds')
    
    def __str__(self):
        return f"{self.refund_id} - {self.amount} - {self.status}"


class Wallet(models.Model):
    """User wallet for store credit/refunds"""
    
    user = models.OneToOneField(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='wallet'
    )
    balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00
    )
    
    # Limits
    minimum_balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00
    )
    maximum_balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=10000.00
    )
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'wallets'
        verbose_name = _('Wallet')
        verbose_name_plural = _('Wallets')
    
    def __str__(self):
        return f"{self.user.email} - Balance: {self.balance}"


class WalletTransaction(models.Model):
    """Wallet transaction history"""
    
    class TransactionType(models.TextChoices):
        CREDIT = 'credit', _('Credit')
        DEBIT = 'debit', _('Debit')
    
    class TransactionSource(models.TextChoices):
        REFUND = 'refund', _('Refund')
        TOPUP = 'topup', _('Top-up')
        PAYMENT = 'payment', _('Payment')
        ADJUSTMENT = 'adjustment', _('Adjustment')
        COMMISSION = 'commission', _('Commission')
    
    wallet = models.ForeignKey(
        Wallet,
        on_delete=models.CASCADE,
        related_name='transactions'
    )
    
    transaction_type = models.CharField(
        max_length=20,
        choices=TransactionType.choices
    )
    source = models.CharField(
        max_length=20,
        choices=TransactionSource.choices
    )
    
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    balance_after = models.DecimalField(max_digits=12, decimal_places=2)
    
    # Reference
    reference_id = models.CharField(max_length=255, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'wallet_transactions'
        ordering = ['-created_at']
        verbose_name = _('Wallet Transaction')
        verbose_name_plural = _('Wallet Transactions')
    
    def __str__(self):
        return f"{self.wallet.user.email} - {self.transaction_type} - {self.amount}"
