from django.urls import path
from . import views

urlpatterns = [
    # Stripe Payment
    path('create-intent/', views.CreatePaymentIntentView.as_view(), name='create-payment-intent'),
    path('confirm/', views.ConfirmPaymentView.as_view(), name='confirm-payment'),
    
    # Payment Methods
    path('methods/', views.PaymentMethodsListView.as_view(), name='payment-methods'),
    
    # Wallet
    path('wallet/', views.WalletDetailView.as_view(), name='wallet'),
    path('wallet/topup/', views.WalletTopUpView.as_view(), name='wallet-topup'),
    path('wallet/pay/', views.PayWithWalletView.as_view(), name='wallet-pay'),
    
    # Transactions
    path('transactions/', views.PaymentTransactionListView.as_view(), name='payment-transactions'),
    
    # Webhook
    path('webhook/', views.WebhookView.as_view(), name='payment-webhook'),
]
