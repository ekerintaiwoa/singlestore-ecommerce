from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from django.db import transaction
from .models import Cart, CartItem, Order, OrderItem, Coupon, CouponUsage
from .serializers import (
    CartSerializer, CartItemSerializer, AddToCartSerializer,
    UpdateCartItemSerializer, OrderListSerializer, OrderDetailSerializer,
    OrderCreateSerializer, CouponSerializer, CouponValidateSerializer,
    CouponResponseSerializer, CheckoutSummarySerializer
)
from decimal import Decimal


class CartView(APIView):
    """View for retrieving and managing cart"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        cart, created = Cart.objects.get_or_create(user=request.user)
        serializer = CartSerializer(cart)
        return Response(serializer.data)


class AddToCartView(APIView):
    """View for adding items to cart"""
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        serializer = AddToCartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        product_id = serializer.validated_data['product_id']
        variant_id = serializer.validated_data.get('variant_id')
        quantity = serializer.validated_data['quantity']
        
        # Get product
        from products.models import Product, ProductVariant
        product = get_object_or_404(Product, id=product_id, status='active')
        
        # Check stock
        if product.stock_quantity < quantity:
            return Response(
                {'error': 'Not enough stock available'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get variant if specified
        variant = None
        if variant_id:
            variant = get_object_or_404(ProductVariant, id=variant_id, product=product)
            if variant.stock_quantity < quantity:
                return Response(
                    {'error': 'Not enough stock available for this variant'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        # Get or create cart
        cart, created = Cart.objects.get_or_create(user=request.user)
        
        # Check if item already in cart
        cart_item, item_created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            variant=variant,
            defaults={
                'vendor': product.vendor,
                'unit_price': variant.final_price if variant else product.price,
                'quantity': quantity
            }
        )
        
        if not item_created:
            cart_item.quantity += quantity
            cart_item.save()
        
        cart.calculate_totals()
        
        return Response(
            CartSerializer(cart).data,
            status=status.HTTP_201_CREATED if item_created else status.HTTP_200_OK
        )


class UpdateCartItemView(APIView):
    """View for updating cart item quantity"""
    permission_classes = [permissions.IsAuthenticated]
    
    def put(self, request, item_id):
        serializer = UpdateCartItemSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        quantity = serializer.validated_data['quantity']
        
        cart = get_object_or_404(Cart, user=request.user)
        cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)
        
        if quantity == 0:
            cart_item.delete()
        else:
            # Check stock
            if cart_item.product.stock_quantity < quantity:
                return Response(
                    {'error': 'Not enough stock available'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            cart_item.quantity = quantity
            cart_item.save()
        
        cart.calculate_totals()
        
        return Response(CartSerializer(cart).data)


class RemoveFromCartView(APIView):
    """View for removing items from cart"""
    permission_classes = [permissions.IsAuthenticated]
    
    def delete(self, request, item_id):
        cart = get_object_or_404(Cart, user=request.user)
        cart_item = get_object_or_404(CartItem, id=item_id, cart=cart)
        cart_item.delete()
        
        cart.calculate_totals()
        
        return Response(CartSerializer(cart).data)


class ClearCartView(APIView):
    """View for clearing cart"""
    permission_classes = [permissions.IsAuthenticated]
    
    def delete(self, request):
        cart = get_object_or_404(Cart, user=request.user)
        cart.items.all().delete()
        cart.calculate_totals()
        
        return Response(CartSerializer(cart).data)


class OrderListView(generics.ListAPIView):
    """View for listing user's orders"""
    serializer_class = OrderListSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Order.objects.filter(
            user=self.request.user
        ).prefetch_related('items')


class OrderDetailView(generics.RetrieveAPIView):
    """View for retrieving order details"""
    serializer_class = OrderDetailSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)
    
    def get_object(self):
        return get_object_or_404(
            self.get_queryset(),
            order_number=self.kwargs.get('order_number')
        )


class OrderCreateView(APIView):
    """View for creating a new order"""
    permission_classes = [permissions.IsAuthenticated]
    
    @transaction.atomic
    def post(self, request):
        serializer = OrderCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Get cart
        cart = get_object_or_404(Cart, user=request.user)
        
        if not cart.items.exists():
            return Response(
                {'error': 'Cart is empty'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Get addresses or handle pickup
        from accounts.models import UserAddress
        fulfillment_type = serializer.validated_data.get('fulfillment_type', 'shipping')
        shipping_address = None
        billing_address = None
        pickup_store = None

        if fulfillment_type == 'pickup':
            pickup_store_id = serializer.validated_data.get('pickup_store_id')
            if not pickup_store_id:
                return Response({'error': 'pickup_store_id is required for pickup orders'}, status=status.HTTP_400_BAD_REQUEST)
            from vendors.models import Vendor
            pickup_store = get_object_or_404(Vendor, id=pickup_store_id)
            # We will set a pickup shipping_address below
            billing_id = serializer.validated_data.get('billing_address_id')
            if billing_id:
                billing_address = get_object_or_404(UserAddress, id=billing_id, user=request.user)
        else:
            shipping_id = serializer.validated_data.get('shipping_address_id')
            billing_id = serializer.validated_data.get('billing_address_id')
            if not shipping_id or not billing_id:
                return Response({'error': 'Shipping and billing addresses are required for shipping orders'}, status=status.HTTP_400_BAD_REQUEST)
            shipping_address = get_object_or_404(UserAddress, id=shipping_id, user=request.user)
            billing_address = get_object_or_404(UserAddress, id=billing_id, user=request.user)
        
        # Validate coupon
        coupon_code = serializer.validated_data.get('coupon_code')
        coupon = None
        coupon_discount = 0
        
        if coupon_code:
            try:
                coupon = Coupon.objects.get(
                    code=coupon_code,
                    is_active=True
                )
                # Validate coupon
                from django.utils import timezone
                if coupon.start_date > timezone.now() or coupon.end_date < timezone.now():
                    return Response(
                        {'error': 'Coupon has expired'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                if coupon.usage_limit and coupon.total_usage_count >= coupon.usage_limit:
                    return Response(
                        {'error': 'Coupon usage limit reached'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                if CouponUsage.objects.filter(coupon=coupon, user=request.user).count() >= coupon.usage_limit_per_user:
                    return Response(
                        {'error': 'You have already used this coupon'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                if cart.subtotal < coupon.minimum_order_amount:
                    return Response(
                        {'error': f'Minimum order amount of {coupon.minimum_order_amount} required'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                
                # Calculate discount
                if coupon.discount_type == 'percentage':
                    from decimal import Decimal as _Decimal
                    coupon_discount = cart.subtotal * (_Decimal(coupon.discount_value) / _Decimal('100'))
                    if coupon.max_discount_amount:
                        coupon_discount = min(coupon_discount, coupon.max_discount_amount)
                elif coupon.discount_type == 'fixed_amount':
                    coupon_discount = min(coupon.discount_value, cart.subtotal)
                
            except Coupon.DoesNotExist:
                return Response(
                    {'error': 'Invalid coupon code'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        # Calculate totals (use Decimal for currency math)
        from decimal import Decimal as _Decimal

        subtotal = cart.subtotal
        # apply German VAT of 19%
        tax_amount = subtotal * _Decimal('0.19')  # 19% tax rate for Germany
        # If pickup, shipping is free
        shipping_amount = _Decimal('0.00') if fulfillment_type == 'pickup' else _Decimal(str(cart.shipping_amount or '0.00'))
        discount_amount = _Decimal(str(coupon_discount or '0.00'))
        total = subtotal + tax_amount + shipping_amount - discount_amount
        
        # Create order
        # Build shipping_address payload
        if fulfillment_type == 'pickup':
            shipping_address_payload = {
                'type': 'pickup',
                'store_id': pickup_store.id,
                'store_name': pickup_store.store_name,
                'address': pickup_store.address,
                'city': pickup_store.city,
                'state': pickup_store.state,
                'country': pickup_store.country,
                'postal_code': pickup_store.postal_code,
                'phone': pickup_store.business_phone,
            }
        else:
            shipping_address_payload = {
                'type': shipping_address.address_type,
                'line_1': shipping_address.address_line_1,
                'line_2': shipping_address.address_line_2,
                'city': shipping_address.city,
                'state': shipping_address.state,
                'country': shipping_address.country,
                'postal_code': shipping_address.postal_code,
                'phone': shipping_address.phone_number
            }

        # Prepare billing payload safely (billing may be optional for pickup)
        if billing_address:
            billing_payload = {
                'type': billing_address.address_type,
                'line_1': billing_address.address_line_1,
                'line_2': billing_address.address_line_2,
                'city': billing_address.city,
                'state': billing_address.state,
                'country': billing_address.country,
                'postal_code': billing_address.postal_code
            }
        else:
            billing_payload = {}

        order = Order.objects.create(
            user=request.user,
            subtotal=subtotal,
            discount_amount=discount_amount,
            tax_amount=tax_amount,
            shipping_amount=shipping_amount,
            total=total,
            status='pending',
            payment_status='pending',
            shipping_address=shipping_address_payload,
            billing_address=billing_payload,
            contact_email=request.user.email,
            contact_phone=shipping_address_payload.get('phone') or request.user.phone_number,
            customer_note=serializer.validated_data.get('customer_note', ''),
            coupon_code=coupon_code,
            coupon_discount=coupon_discount,
            payment_method=serializer.validated_data['payment_method'],
            ip_address=self.get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', '')
        )
        
        # Create order items
        for cart_item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=cart_item.product,
                variant=cart_item.variant,
                vendor=cart_item.vendor,
                product_name=cart_item.product.name,
                product_sku=cart_item.product.sku,
                variant_name=cart_item.variant.variant_name if cart_item.variant else None,
                unit_price=cart_item.unit_price,
                quantity=cart_item.quantity,
                tax_amount=0,  # Calculate per item tax
                total=cart_item.subtotal
            )
            
            # Update product stock
            if cart_item.variant:
                cart_item.variant.stock_quantity -= cart_item.quantity
                cart_item.variant.save()
            cart_item.product.stock_quantity -= cart_item.quantity
            cart_item.product.total_sales += cart_item.quantity
            cart_item.product.save()
        
        # Record coupon usage
        if coupon:
            CouponUsage.objects.create(
                coupon=coupon,
                user=request.user,
                order=order,
                discount_amount=coupon_discount
            )
            coupon.total_usage_count += 1
            coupon.save()
        
        # Clear cart
        cart.items.all().delete()
        cart.calculate_totals()
        
        # --- SEND EMAILS ---
        try:
            from django.core.mail import send_mail
            from django.conf import settings
            
            admin_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'admin@marketplace.com')
            
            # Send Email to Admin
            send_mail(
                subject=f'New Order Placed: {order.order_number}',
                message=f'A new order has been placed by {request.user.email}.\nOrder Total: €{order.total}\nPayment Method: {order.payment_method}',
                from_email=admin_email,
                recipient_list=[admin_email],
                fail_silently=True,
            )
            
            # Send Email to Vendors
            vendor_order_items = {}
            for item in order.items.all():
                if item.vendor not in vendor_order_items:
                    vendor_order_items[item.vendor] = []
                vendor_order_items[item.vendor].append(item)
                
            for vendor, items in vendor_order_items.items():
                if vendor and vendor.user and getattr(vendor.user, 'email', None):
                    items_list = "\n".join([f"- {i.quantity}x {i.product_name}" for i in items])
                    send_mail(
                        subject=f'New Order Received: {order.order_number}',
                        message=f'You have received a new order!\n\nItems to fulfill:\n{items_list}\n\nPlease log in to your dashboard to process this order.',
                        from_email=admin_email,
                        recipient_list=[vendor.user.email],
                        fail_silently=True,
                    )
        except Exception as e:
            print(f"Error sending order emails: {e}")
        # -------------------
        
        return Response(
            OrderDetailSerializer(order).data,
            status=status.HTTP_201_CREATED
        )
    
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class OrderCancelView(APIView):
    """View for cancelling an order"""
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, order_number):
        order = get_object_or_404(
            Order,
            order_number=order_number,
            user=request.user
        )
        
        if order.status in ['delivered', 'cancelled']:
            return Response(
                {'error': 'Order cannot be cancelled'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        from django.utils import timezone
        order.status = 'cancelled'
        order.cancelled_at = timezone.now()
        order.save()
        
        # Restore stock
        for item in order.items.all():
            if item.product:
                item.product.stock_quantity += item.quantity
                item.product.save()
            if item.variant:
                item.variant.stock_quantity += item.quantity
                item.variant.save()
        
        return Response({'message': 'Order cancelled successfully'})


class CouponListView(generics.ListAPIView):
    """View for listing available coupons"""
    serializer_class = CouponSerializer
    permission_classes = [permissions.AllowAny]
    
    def get_queryset(self):
        from django.utils import timezone
        return Coupon.objects.filter(
            is_active=True,
            start_date__lte=timezone.now(),
            end_date__gte=timezone.now()
        )


class CouponValidateView(APIView):
    """View for validating a coupon"""
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        serializer = CouponValidateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        code = serializer.validated_data['code']
        cart_total = serializer.validated_data['cart_total']
        
        try:
            coupon = Coupon.objects.get(code=code, is_active=True)
            
            # Validate
            from django.utils import timezone
            if coupon.start_date > timezone.now() or coupon.end_date < timezone.now():
                return Response(
                    CouponResponseSerializer({
                        'valid': False,
                        'message': 'Coupon has expired'
                    }).data
                )
            
            if coupon.usage_limit and coupon.total_usage_count >= coupon.usage_limit:
                return Response(
                    CouponResponseSerializer({
                        'valid': False,
                        'message': 'Coupon usage limit reached'
                    }).data
                )
            
            if CouponUsage.objects.filter(coupon=coupon, user=request.user).count() >= coupon.usage_limit_per_user:
                return Response(
                    CouponResponseSerializer({
                        'valid': False,
                        'message': 'You have already used this coupon'
                    }).data
                )
            
            if cart_total < coupon.minimum_order_amount:
                return Response(
                    CouponResponseSerializer({
                        'valid': False,
                        'message': f'Minimum order amount of {coupon.minimum_order_amount} required'
                    }).data
                )
            
            # Calculate discount
            discount_amount = 0
            if coupon.discount_type == 'percentage':
                discount_amount = cart_total * (coupon.discount_value / 100)
                if coupon.max_discount_amount:
                    discount_amount = min(discount_amount, coupon.max_discount_amount)
            elif coupon.discount_type == 'fixed_amount':
                discount_amount = min(coupon.discount_value, cart_total)
            
            return Response(
                CouponResponseSerializer({
                    'valid': True,
                    'code': coupon.code,
                    'discount_type': coupon.discount_type,
                    'discount_value': coupon.discount_value,
                    'discount_amount': discount_amount
                }).data
            )
            
        except Coupon.DoesNotExist:
            return Response(
                CouponResponseSerializer({
                    'valid': False,
                    'message': 'Invalid coupon code'
                }).data
            )


class CheckoutSummaryView(APIView):
    """View for checkout summary"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        cart = get_object_or_404(Cart, user=request.user)
        
        # Get default addresses
        from accounts.models import UserAddress
        shipping_address = UserAddress.objects.filter(
            user=request.user,
            is_default=True
        ).first()
        billing_address = UserAddress.objects.filter(
            user=request.user,
            is_default=True
        ).first()
        
        # Payment methods
        payment_methods = [
            {'id': 'stripe', 'name': 'Credit/Debit Card', 'icon': 'credit-card'},
            {'id': 'paypal', 'name': 'PayPal', 'icon': 'paypal'},
            {'id': 'cod', 'name': 'Cash on Delivery', 'icon': 'money-bill'},
        ]
        
        # Shipping options (use Decimal for currency arithmetic)
        shipping_options = [
            {'id': 'standard', 'name': 'Standard Shipping', 'cost': Decimal('5.00'), 'days': '3-5'},
            {'id': 'express', 'name': 'Express Shipping', 'cost': Decimal('15.00'), 'days': '1-2'},
        ]
        # Pickup option
        pickup_option = {'id': 'pickup', 'name': 'Pickup at Store', 'cost': Decimal('0.00'), 'notes': 'Collect from vendor store'}
        shipping_options.append(pickup_option)

        # Vendors in cart (for pickup selection)
        vendors = []
        vendor_ids = set()
        for item in cart.items.all():
            v = item.vendor
            if v.id not in vendor_ids:
                vendors.append({'id': v.id, 'name': v.store_name})
                vendor_ids.add(v.id)
        
        # Calculate totals (use Decimal for all numeric operations)
        from accounts.serializers import UserAddressSerializer

        subtotal = cart.subtotal
        estimated_tax = subtotal * Decimal('0.08')
        shipping_cost = Decimal('5.00')  # Default shipping
        order_total = subtotal + estimated_tax + shipping_cost
        
        return Response({
            'cart': CartSerializer(cart).data,
            'shipping_address': UserAddressSerializer(shipping_address).data if shipping_address else None,
            'billing_address': UserAddressSerializer(billing_address).data if billing_address else None,
            'available_payment_methods': payment_methods,
            'estimated_tax': estimated_tax,
            'shipping_options': shipping_options,
            'available_pickup_vendors': vendors,
            'order_total': order_total
        })
