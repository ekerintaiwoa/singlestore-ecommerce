import stripe
from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from django.conf import settings
from django.utils import timezone
from orders.models import Order
from .models import PaymentTransaction, PaymentMethodConfig, Wallet, WalletTransaction
from .serializers import (
    PaymentTransactionSerializer, PaymentMethodConfigSerializer,
    WalletSerializer, WalletTransactionSerializer
)

# Configure Stripe
stripe.api_key = settings.STRIPE_SECRET_KEY


class CreatePaymentIntentView(APIView):
    """View for creating a Stripe payment intent"""
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        order_number = request.data.get('order_number')
        
        if not order_number:
            return Response(
                {'error': 'Order number is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        order = get_object_or_404(
            Order,
            order_number=order_number,
            user=request.user
        )
        
        if order.payment_status == 'paid':
            return Response(
                {'error': 'Order is already paid'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Create payment intent
            intent = stripe.PaymentIntent.create(
                amount=int(order.total * 100),  # Convert to cents
                currency=order.currency.lower() if hasattr(order, 'currency') else 'eur',
                metadata={
                    'order_number': order.order_number,
                    'user_id': str(request.user.id)
                }
            )
            
            # Create payment transaction record
            PaymentTransaction.objects.create(
                order=order,
                transaction_id=intent.id,
                gateway='stripe',
                amount=order.total,
                currency='EUR',
                status='pending',
                gateway_response=intent
            )
            
            return Response({
                'client_secret': intent.client_secret,
                'payment_intent_id': intent.id
            })
            
        except stripe.error.StripeError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class ConfirmPaymentView(APIView):
    """View for confirming a payment"""
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        payment_intent_id = request.data.get('payment_intent_id')
        
        if not payment_intent_id:
            return Response(
                {'error': 'Payment intent ID is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Retrieve payment intent
            intent = stripe.PaymentIntent.retrieve(payment_intent_id)
            
            # Update payment transaction
            transaction = get_object_or_404(
                PaymentTransaction,
                transaction_id=payment_intent_id
            )
            
            if intent.status == 'succeeded':
                transaction.status = 'completed'
                transaction.completed_at = timezone.now()
                transaction.save()
                
                # Update order
                order = transaction.order
                order.payment_status = 'paid'
                order.payment_transaction_id = payment_intent_id
                order.paid_at = timezone.now()
                order.save()
                
                return Response({
                    'status': 'success',
                    'message': 'Payment completed successfully'
                })
            else:
                transaction.status = 'failed'
                transaction.error_message = intent.last_payment_error.message if intent.last_payment_error else 'Payment failed'
                transaction.save()
                
                return Response(
                    {'error': 'Payment failed'},
                    status=status.HTTP_400_BAD_REQUEST
                )
                
        except stripe.error.StripeError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class PaymentMethodsListView(generics.ListAPIView):
    """View for listing available payment methods"""
    permission_classes = [permissions.AllowAny]
    
    def get_queryset(self):
        return PaymentMethodConfig.objects.filter(is_enabled=True)
    
    def get_serializer_class(self):
        from .serializers import PaymentMethodConfigSerializer
        return PaymentMethodConfigSerializer


class WalletDetailView(APIView):
    """View for retrieving wallet details"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        wallet, created = Wallet.objects.get_or_create(
            user=request.user,
            defaults={'balance': 0}
        )
        
        return Response({
            'balance': wallet.balance,
            'currency': 'EUR',
            'transactions': WalletTransactionSerializer(
                wallet.transactions.all()[:10],
                many=True
            ).data
        })


class WalletTopUpView(APIView):
    """View for topping up wallet"""
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        amount = request.data.get('amount')
        payment_method = request.data.get('payment_method')
        
        if not amount or float(amount) <= 0:
            return Response(
                {'error': 'Valid amount is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        wallet, created = Wallet.objects.get_or_create(
            user=request.user,
            defaults={'balance': 0}
        )
        
        # Process payment (simplified)
        if payment_method == 'stripe':
            # Create Stripe payment intent for wallet top-up
            try:
                intent = stripe.PaymentIntent.create(
                    amount=int(float(amount) * 100),
                    currency='eur',
                    metadata={'type': 'wallet_topup', 'user_id': str(request.user.id)}
                )
                
                return Response({
                    'client_secret': intent.client_secret,
                    'payment_intent_id': intent.id
                })
                
            except stripe.error.StripeError as e:
                return Response(
                    {'error': str(e)},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        return Response(
            {'error': 'Invalid payment method'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    def put(self, request):
        """Confirm wallet top-up"""
        payment_intent_id = request.data.get('payment_intent_id')
        
        try:
            intent = stripe.PaymentIntent.retrieve(payment_intent_id)
            
            if intent.status == 'succeeded':
                amount = intent.amount / 100
                
                wallet, created = Wallet.objects.get_or_create(
                    user=request.user,
                    defaults={'balance': 0}
                )
                
                # Update balance
                wallet.balance += amount
                wallet.save()
                
                # Create transaction record
                WalletTransaction.objects.create(
                    wallet=wallet,
                    transaction_type='credit',
                    source='topup',
                    amount=amount,
                    balance_after=wallet.balance,
                    reference_id=payment_intent_id
                )
                
                return Response({
                    'message': 'Wallet topped up successfully',
                    'new_balance': wallet.balance
                })
            else:
                return Response(
                    {'error': 'Payment failed'},
                    status=status.HTTP_400_BAD_REQUEST
                )
                
        except stripe.error.StripeError as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )


class PayWithWalletView(APIView):
    """View for paying with wallet"""
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        order_number = request.data.get('order_number')
        
        order = get_object_or_404(
            Order,
            order_number=order_number,
            user=request.user
        )
        
        wallet = get_object_or_404(Wallet, user=request.user)
        
        if wallet.balance < order.total:
            return Response(
                {'error': 'Insufficient wallet balance'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Deduct from wallet
        wallet.balance -= order.total
        wallet.save()
        
        # Create transaction record
        WalletTransaction.objects.create(
            wallet=wallet,
            transaction_type='debit',
            source='payment',
            amount=order.total,
            balance_after=wallet.balance,
            reference_id=order.order_number
        )
        
        # Update order
        order.payment_status = 'paid'
        order.payment_method = 'wallet'
        order.paid_at = timezone.now()
        order.save()
        
        return Response({
            'message': 'Payment successful',
            'remaining_balance': wallet.balance
        })


class PaymentTransactionListView(generics.ListAPIView):
    """View for listing payment transactions"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        from .models import PaymentTransaction
        return PaymentTransaction.objects.filter(
            order__user=self.request.user
        )
    
    def get_serializer_class(self):
        from .serializers import PaymentTransactionSerializer
        return PaymentTransactionSerializer


class WebhookView(APIView):
    """View for handling Stripe webhooks"""
    permission_classes = [permissions.AllowAny]
    
    def post(self, request):
        payload = request.body
        sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
        
        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
            )
        except ValueError:
            return Response(status=400)
        except stripe.error.SignatureVerificationError:
            return Response(status=400)
        
        # Handle events
        if event['type'] == 'payment_intent.succeeded':
            payment_intent = event['data']['object']
            
            # Update payment transaction
            try:
                transaction = PaymentTransaction.objects.get(
                    transaction_id=payment_intent['id']
                )
                transaction.status = 'completed'
                transaction.completed_at = timezone.now()
                transaction.save()
                
                # Update order
                order = transaction.order
                order.payment_status = 'paid'
                order.paid_at = timezone.now()
                order.save()
                
            except PaymentTransaction.DoesNotExist:
                pass
        
        elif event['type'] == 'payment_intent.payment_failed':
            payment_intent = event['data']['object']
            
            try:
                transaction = PaymentTransaction.objects.get(
                    transaction_id=payment_intent['id']
                )
                transaction.status = 'failed'
                transaction.error_message = payment_intent['last_payment_error']['message']
                transaction.save()
            except PaymentTransaction.DoesNotExist:
                pass
        
        return Response(status=200)
