from rest_framework import generics, status, permissions, filters
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from django_filters.rest_framework import DjangoFilterBackend
from django.shortcuts import get_object_or_404
from django.db import models
from .models import (
    ProductCategory, Product, ProductReview,
    Wishlist, ProductView
)
from .serializers import (
    ProductCategorySerializer, ProductListSerializer, ProductDetailSerializer,
    ProductCreateSerializer, ProductUpdateSerializer, ProductReviewSerializer,
    WishlistSerializer, WishlistCreateSerializer, ProductSearchSerializer,
    FeaturedProductSerializer
)
from rest_framework.pagination import PageNumberPagination

class Page24Pagination(PageNumberPagination):
    page_size = 24
    page_size_query_param = 'page_size'
    max_page_size = 100



class ProductCategoryListView(generics.ListAPIView):
    """View for listing product categories"""
    queryset = ProductCategory.objects.filter(is_active=True, parent=None)
    serializer_class = ProductCategorySerializer
    permission_classes = [permissions.AllowAny]


class ProductCategoryDetailView(generics.RetrieveAPIView):
    """View for retrieving a product category"""
    queryset = ProductCategory.objects.filter(is_active=True)
    serializer_class = ProductCategorySerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'slug'


class ProductListView(generics.ListAPIView):
    """View for listing products"""
    serializer_class = ProductListSerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'status', 'stock_status', 'is_featured']
    search_fields = ['name', 'description', 'sku', 'tags']
    ordering_fields = ['price', 'rating', 'total_sales', 'created_at', 'name']
    ordering = ['-created_at']
    
    def get_queryset(self):
        queryset = Product.objects.filter(status='active')
        
        # Filter by category slug
        category_slug = self.request.query_params.get('category')
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)
        
        # Filter by price range
        min_price = self.request.query_params.get('min_price')
        max_price = self.request.query_params.get('max_price')
        if min_price:
            queryset = queryset.filter(price__gte=min_price)
        if max_price:
            queryset = queryset.filter(price__lte=max_price)
        
        # Filter by rating
        min_rating = self.request.query_params.get('min_rating')
        if min_rating:
            queryset = queryset.filter(rating__gte=min_rating)
        
        # Filter by product type
        product_type = self.request.query_params.get('product_type')
        if product_type:
            queryset = queryset.filter(product_type=product_type)
        
        return queryset.select_related('category')


class ProductDetailView(generics.RetrieveAPIView):
    """View for retrieving product details"""
    queryset = Product.objects.filter(status='active')
    serializer_class = ProductDetailSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'slug'
    
    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context
    
    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        
        # Track product view
        ProductView.objects.create(
            product=instance,
            user=request.user if request.user.is_authenticated else None,
            session_id=request.session.session_key,
            ip_address=self.get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', '')
        )
        
        # Increment view count
        instance.view_count += 1
        instance.save(update_fields=['view_count'])
        
        serializer = self.get_serializer(instance)
        return Response(serializer.data)
    
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip


class ProductCreateView(generics.CreateAPIView):
    """View for creating a new product"""
    queryset = Product.objects.all()
    serializer_class = ProductCreateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        serializer.save()


class ProductUpdateView(generics.UpdateAPIView):
    """View for updating product information"""
    serializer_class = ProductUpdateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Product.objects.all()


class ProductDeleteView(generics.DestroyAPIView):
    """View for deleting a product"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Product.objects.all()
    
    def perform_destroy(self, instance):
        instance.status = 'inactive'
        instance.save()


class ProductReviewListView(generics.ListAPIView):
    """View for listing product reviews"""
    serializer_class = ProductReviewSerializer
    permission_classes = [permissions.AllowAny]
    
    def get_queryset(self):
        product_slug = self.kwargs.get('slug')
        product = get_object_or_404(Product, slug=product_slug)
        return ProductReview.objects.filter(
            product=product, is_approved=True
        ).select_related('user')


class ProductReviewCreateView(generics.CreateAPIView):
    """View for creating a product review"""
    queryset = ProductReview.objects.all()
    serializer_class = ProductReviewSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        product = get_object_or_404(Product, slug=self.kwargs.get('slug'))
        
        # Check if user has already reviewed
        if ProductReview.objects.filter(
            product=product, user=self.request.user
        ).exists():
            raise serializers.ValidationError(
                {'error': 'You have already reviewed this product'}
            )
        
        # Check if user has purchased the product
        from orders.models import OrderItem
        has_purchased = OrderItem.objects.filter(
            order__user=self.request.user,
            product=product,
            order__status='delivered'
        ).exists()
        
        serializer.save(
            product=product,
            user=self.request.user,
            is_verified_purchase=has_purchased
        )


class WishlistListView(generics.ListAPIView):
    """View for listing user's wishlist"""
    serializer_class = WishlistSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Wishlist.objects.filter(
            user=self.request.user
        ).select_related('product')


class WishlistAddView(generics.CreateAPIView):
    """View for adding to wishlist"""
    serializer_class = WishlistCreateSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def create(self, request, *args, **kwargs):
        product_id = request.data.get('product')
        
        if not product_id:
            return Response(
                {'error': 'Product ID is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        product = get_object_or_404(Product, id=product_id)
        
        wishlist_item, created = Wishlist.objects.get_or_create(
            user=request.user,
            product=product
        )
        
        if not created:
            wishlist_item.delete()
            return Response(
                {'message': 'Product removed from wishlist'},
                status=status.HTTP_200_OK
            )
        
        serializer = WishlistSerializer(wishlist_item)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class WishlistRemoveView(generics.DestroyAPIView):
    """View for removing from wishlist"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Wishlist.objects.filter(user=self.request.user)
    
    def get_object(self):
        product_id = self.kwargs.get('product_id')
        return get_object_or_404(
            Wishlist,
            user=self.request.user,
            product_id=product_id
        )


class ProductSearchView(generics.ListAPIView):
    """View for searching products"""
    serializer_class = ProductSearchSerializer
    permission_classes = [permissions.AllowAny]
    
    def get_queryset(self):
        queryset = Product.objects.filter(status='active')
        
        # Search query
        query = self.request.query_params.get('q')
        if query:
            queryset = queryset.filter(
                models.Q(name__icontains=query) |
                models.Q(description__icontains=query) |
                models.Q(sku__icontains=query) |
                models.Q(tags__icontains=query)
            )
        
        # Filter by category
        category = self.request.query_params.get('category')
        if category:
            queryset = queryset.filter(
                models.Q(category__slug=category) |
                models.Q(category__parent__slug=category)
            )
        
        return queryset.select_related('category')


class FeaturedProductsView(generics.ListAPIView):
    """View for listing featured products"""
    serializer_class = FeaturedProductSerializer
    permission_classes = [permissions.AllowAny]
    
    def get_queryset(self):
        return Product.objects.filter(
            status='active',
            is_featured=True
        ).select_related('category')[:12]


class BestsellerProductsView(generics.ListAPIView):
    """View for listing bestseller products"""
    serializer_class = FeaturedProductSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = Page24Pagination
    
    def get_queryset(self):
        return Product.objects.filter(
            status='active',
            is_bestseller=True
        )


class NewArrivalsView(generics.ListAPIView):
    """View for listing new arrivals"""
    serializer_class = FeaturedProductSerializer
    permission_classes = [permissions.AllowAny]
    
    def get_queryset(self):
        from django.utils import timezone
        from datetime import timedelta
        
        recent_date = timezone.now() - timedelta(days=30)
        return Product.objects.filter(
            status='active',
            created_at__gte=recent_date
        ).order_by('-created_at')[:12]


class RelatedProductsView(generics.ListAPIView):
    """View for listing related products"""
    serializer_class = ProductListSerializer
    permission_classes = [permissions.AllowAny]
    
    def get_queryset(self):
        product = get_object_or_404(Product, slug=self.kwargs.get('slug'))
        
        # Get products in same category
        related = Product.objects.filter(
            category=product.category,
            status='active'
        ).exclude(id=product.id)
        # Ensure no implicit ordering is present when combining querysets
        related = related.order_by()
        
        # If not enough, add other products from same category
        if related.count() < 8:
            other_products = Product.objects.filter(
                status='active'
            ).exclude(id=product.id).exclude(category=product.category)
            other_products = other_products.order_by('?')
            # Note: union() can be tricky with different orderings, 
            # so we'll just return what we have or pad with randoms
            # For simplicity in this refactor, we'll just return what's in the category
            # or add random products if needed.
            return (related | other_products)[:8]
        
        return related[:8]
