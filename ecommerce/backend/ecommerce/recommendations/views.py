from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from django.db.models import Avg, Count, Q
from .models import (
    UserProductInteraction, ProductSimilarity,
    UserRecommendation, TrendingProduct, FrequentlyBoughtTogether
)
from products.models import Product


class PersonalizedRecommendationsView(APIView):
    """View for getting personalized product recommendations"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        # Get pre-computed recommendations
        recommendations = UserRecommendation.objects.filter(
            user=request.user,
            was_dismissed=False
        ).select_related('product').order_by('-score')[:20]
        
        if recommendations.exists():
            from products.serializers import ProductListSerializer
            products = [r.product for r in recommendations]
            return Response(ProductListSerializer(products, many=True).data)
        
        # Fallback: Get recommendations based on user's browsing history
        user_interactions = UserProductInteraction.objects.filter(
            user=request.user
        ).values('product').annotate(
            interaction_count=Count('id')
        ).order_by('-interaction_count')[:5]
        
        if user_interactions.exists():
            viewed_product_ids = [i['product'] for i in user_interactions]
            
            # Get similar products
            similar_products = Product.objects.filter(
                productsimilarity_set__product_a__in=viewed_product_ids
            ).exclude(
                id__in=viewed_product_ids
            ).annotate(
                avg_similarity=Avg('productsimilarity_set__similarity_score')
            ).order_by('-avg_similarity')[:20]
            
            from products.serializers import ProductListSerializer
            return Response(ProductListSerializer(similar_products, many=True).data)
        
        # Fallback: Return trending products
        return self.get_trending_products()
    
    def get_trending_products(self):
        trending = TrendingProduct.objects.filter(
            period='daily'
        ).select_related('product').order_by('rank')[:20]
        
        from products.serializers import ProductListSerializer
        products = [t.product for t in trending]
        return Response(ProductListSerializer(products, many=True).data)


class TrendingProductsView(APIView):
    """View for getting trending products"""
    permission_classes = [permissions.AllowAny]
    
    def get(self, request):
        period = request.query_params.get('period', 'daily')
        
        trending = TrendingProduct.objects.filter(
            period=period
        ).select_related('product').order_by('rank')[:20]
        
        if not trending.exists():
            # Generate trending on the fly
            trending_products = Product.objects.filter(
                status='active'
            ).order_by('-view_count', '-total_sales')[:20]
            
            from products.serializers import ProductListSerializer
            return Response(ProductListSerializer(trending_products, many=True).data)
        
        from products.serializers import ProductListSerializer
        products = [t.product for t in trending]
        return Response(ProductListSerializer(products, many=True).data)


class FrequentlyBoughtTogetherView(APIView):
    """View for getting frequently bought together products"""
    permission_classes = [permissions.AllowAny]
    
    def get(self, request, product_id):
        product = get_object_or_404(Product, id=product_id)
        
        # Get frequently bought together products
        fbt = FrequentlyBoughtTogether.objects.filter(
            primary_product=product
        ).select_related('related_product').order_by('-confidence_score')[:10]
        
        if fbt.exists():
            from products.serializers import ProductListSerializer
            products = [f.related_product for f in fbt]
            return Response(ProductListSerializer(products, many=True).data)
        
        # Fallback: Get products from same category
        related = Product.objects.filter(
            category=product.category,
            status='active'
        ).exclude(id=product.id)[:10]
        
        from products.serializers import ProductListSerializer
        return Response(ProductListSerializer(related, many=True).data)


class SimilarProductsView(APIView):
    """View for getting similar products"""
    permission_classes = [permissions.AllowAny]
    
    def get(self, request, product_id):
        product = get_object_or_404(Product, id=product_id)
        
        # Get pre-computed similar products
        similar = ProductSimilarity.objects.filter(
            product_a=product
        ).select_related('product_b').order_by('-similarity_score')[:10]
        
        if similar.exists():
            from products.serializers import ProductListSerializer
            products = [s.product_b for s in similar]
            return Response(ProductListSerializer(products, many=True).data)
        
        # Fallback: Get products from same category
        related = Product.objects.filter(
            category=product.category,
            status='active'
        ).exclude(id=product.id)[:10]
        
        from products.serializers import ProductListSerializer
        return Response(ProductListSerializer(related, many=True).data)


class NewArrivalsView(APIView):
    """View for getting new arrivals"""
    permission_classes = [permissions.AllowAny]
    
    def get(self, request):
        from django.utils import timezone
        from datetime import timedelta
        
        recent_date = timezone.now() - timedelta(days=30)
        
        new_products = Product.objects.filter(
            status='active',
            created_at__gte=recent_date
        ).order_by('-created_at')[:20]
        
        from products.serializers import ProductListSerializer
        return Response(ProductListSerializer(new_products, many=True).data)


class RecommendedForYouView(APIView):
    """View for getting "Recommended for You" products"""
    permission_classes = [permissions.IsAuthenticated]
    
    def get(self, request):
        # Get user's favorite categories
        favorite_categories = UserProductInteraction.objects.filter(
            user=request.user,
            interaction_type__in=['view', 'add_to_cart', 'purchase']
        ).values('product__category').annotate(
            count=Count('id')
        ).order_by('-count')[:3]
        
        if favorite_categories.exists():
            category_ids = [c['product__category'] for c in favorite_categories if c['product__category']]
            
            recommended = Product.objects.filter(
                category__in=category_ids,
                status='active'
            ).exclude(
                userproductinteraction__user=request.user,
                userproductinteraction__interaction_type='purchase'
            ).order_by('-rating', '-total_sales')[:20]
            
            from products.serializers import ProductListSerializer
            return Response(ProductListSerializer(recommended, many=True).data)
        
        # Fallback: Return bestsellers
        bestsellers = Product.objects.filter(
            status='active'
        ).order_by('-total_sales')[:20]
        
        from products.serializers import ProductListSerializer
        return Response(ProductListSerializer(bestsellers, many=True).data)


class TrackInteractionView(APIView):
    """View for tracking user product interactions"""
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        product_id = request.data.get('product_id')
        interaction_type = request.data.get('interaction_type')
        value = request.data.get('value')
        
        if not product_id or not interaction_type:
            return Response(
                {'error': 'Product ID and interaction type are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        product = get_object_or_404(Product, id=product_id)
        
        # Create interaction record
        UserProductInteraction.objects.create(
            user=request.user,
            product=product,
            interaction_type=interaction_type,
            value=value,
            session_id=request.session.session_key,
            source_page=request.data.get('source_page'),
            device_type=request.data.get('device_type')
        )
        
        return Response({'message': 'Interaction tracked successfully'})


class DismissRecommendationView(APIView):
    """View for dismissing a recommendation"""
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        product_id = request.data.get('product_id')
        
        if not product_id:
            return Response(
                {'error': 'Product ID is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        UserRecommendation.objects.filter(
            user=request.user,
            product_id=product_id
        ).update(was_dismissed=True)
        
        return Response({'message': 'Recommendation dismissed'})


class HomePageRecommendationsView(APIView):
    """View for getting all homepage recommendations"""
    permission_classes = [permissions.AllowAny]
    
    def get(self, request):
        from products.serializers import ProductListSerializer
        
        response_data = {}
        
        # Featured products
        featured = Product.objects.filter(
            status='active',
            is_featured=True
        ).select_related('category')[:8]
        response_data['featured_products'] = ProductListSerializer(featured, many=True).data
        
        # Bestsellers
        bestsellers = Product.objects.filter(
            status='active'
        ).order_by('-total_sales')[:8]
        response_data['bestsellers'] = ProductListSerializer(bestsellers, many=True).data
        
        # New arrivals
        from django.utils import timezone
        from datetime import timedelta
        recent_date = timezone.now() - timedelta(days=30)
        new_arrivals = Product.objects.filter(
            status='active',
            created_at__gte=recent_date
        ).order_by('-created_at')[:8]
        response_data['new_arrivals'] = ProductListSerializer(new_arrivals, many=True).data
        
        # Personalized recommendations (if authenticated)
        if request.user.is_authenticated:
            personalized = UserRecommendation.objects.filter(
                user=request.user,
                was_dismissed=False
            ).select_related('product').order_by('-score')[:8]
            
            if personalized.exists():
                products = [r.product for r in personalized]
                response_data['recommended_for_you'] = ProductListSerializer(products, many=True).data
        
        return Response(response_data)


# ML-based recommendation generation (to be run periodically)
def generate_recommendations():
    """Generate recommendations using collaborative filtering"""
    from sklearn.metrics.pairwise import cosine_similarity
    import numpy as np
    import pandas as pd
    
    # Get user-product interaction matrix
    interactions = UserProductInteraction.objects.filter(
        interaction_type__in=['view', 'add_to_cart', 'purchase']
    ).values('user_id', 'product_id').annotate(
        weight=Count('id')
    )
    
    if not interactions.exists():
        return
    
    # Create DataFrame
    df = pd.DataFrame(interactions)
    
    # Create user-product matrix
    user_product_matrix = df.pivot_table(
        index='user_id',
        columns='product_id',
        values='weight',
        fill_value=0
    )
    
    # Calculate user similarity
    user_similarity = cosine_similarity(user_product_matrix)
    user_similarity_df = pd.DataFrame(
        user_similarity,
        index=user_product_matrix.index,
        columns=user_product_matrix.index
    )
    
    # Generate recommendations for each user
    for user_id in user_product_matrix.index:
        # Get similar users
        similar_users = user_similarity_df[user_id].sort_values(ascending=False)[1:11]
        
        # Get products from similar users
        similar_user_ids = similar_users.index.tolist()
        
        # Products the user hasn't interacted with
        user_products = set(user_product_matrix.loc[user_id][user_product_matrix.loc[user_id] > 0].index)
        
        # Recommendations from similar users
        recommendations = {}
        for similar_user_id in similar_user_ids:
            similarity_score = similar_users[similar_user_id]
            similar_user_products = user_product_matrix.loc[similar_user_id]
            
            for product_id, weight in similar_user_products.items():
                if weight > 0 and product_id not in user_products:
                    if product_id not in recommendations:
                        recommendations[product_id] = 0
                    recommendations[product_id] += weight * similarity_score
        
        # Save recommendations
        for product_id, score in sorted(recommendations.items(), key=lambda x: x[1], reverse=True)[:20]:
            UserRecommendation.objects.update_or_create(
                user_id=user_id,
                product_id=product_id,
                recommendation_type='personalized',
                defaults={'score': score}
            )


def calculate_product_similarities():
    """Calculate product similarities using content-based filtering"""
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    
    products = Product.objects.filter(status='active')
    
    if not products.exists():
        return
    
    # Create product content for TF-IDF
    product_content = []
    product_ids = []
    
    for product in products:
        content = f"{product.name} {product.description} {product.category.name if product.category else ''}"
        product_content.append(content)
        product_ids.append(product.id)
    
    # Calculate TF-IDF
    vectorizer = TfidfVectorizer(stop_words='english')
    tfidf_matrix = vectorizer.fit_transform(product_content)
    
    # Calculate similarity
    similarity_matrix = cosine_similarity(tfidf_matrix)
    
    # Save similarities
    for i, product_a_id in enumerate(product_ids):
        for j, product_b_id in enumerate(product_ids):
            if i != j:
                similarity_score = similarity_matrix[i][j]
                if similarity_score > 0.1:  # Only save meaningful similarities
                    ProductSimilarity.objects.update_or_create(
                        product_a_id=product_a_id,
                        product_b_id=product_b_id,
                        similarity_type='content',
                        defaults={'similarity_score': similarity_score}
                    )


def calculate_trending_products():
    """Calculate trending products"""
    from django.utils import timezone
    from datetime import timedelta
    
    today = timezone.now().date()
    yesterday = today - timedelta(days=1)
    
    # Calculate daily trending
    daily_interactions = UserProductInteraction.objects.filter(
        created_at__date=yesterday
    ).values('product').annotate(
        view_count=Count('id', filter=Q(interaction_type='view')),
        cart_count=Count('id', filter=Q(interaction_type='add_to_cart')),
        purchase_count=Count('id', filter=Q(interaction_type='purchase'))
    )
    
    # Calculate trending score
    for interaction in daily_interactions:
        score = (
            interaction['view_count'] * 1 +
            interaction['cart_count'] * 5 +
            interaction['purchase_count'] * 10
        )
        
        TrendingProduct.objects.update_or_create(
            product_id=interaction['product'],
            period='daily',
            period_date=yesterday,
            defaults={
                'view_count': interaction['view_count'],
                'cart_add_count': interaction['cart_count'],
                'purchase_count': interaction['purchase_count'],
                'trending_score': score
            }
        )
    
    # Update ranks
    trending = TrendingProduct.objects.filter(
        period='daily',
        period_date=yesterday
    ).order_by('-trending_score')
    
    for rank, product in enumerate(trending, 1):
        product.rank = rank
        product.save(update_fields=['rank'])


def calculate_frequently_bought_together():
    """Calculate frequently bought together products"""
    from django.db.models import Count, F
    from orders.models import Order, OrderItem
    
    # Get orders with multiple items
    multi_item_orders = OrderItem.objects.filter(
        order__status='delivered'
    ).values('order').annotate(
        item_count=Count('id')
    ).filter(item_count__gt=1)
    
    # Calculate product pairs
    from collections import defaultdict
    product_pairs = defaultdict(int)
    
    for order_data in multi_item_orders:
        order_id = order_data['order']
        items = OrderItem.objects.filter(order_id=order_id).values_list('product_id', flat=True)
        
        for i, product_a in enumerate(items):
            for product_b in items[i+1:]:
                if product_a and product_b:
                    pair = tuple(sorted([product_a, product_b]))
                    product_pairs[pair] += 1
    
    # Save frequently bought together
    for (product_a, product_b), count in product_pairs.items():
        if count >= 3:  # Minimum threshold
            # Calculate confidence
            total_a = OrderItem.objects.filter(product_id=product_a).count()
            confidence = count / total_a if total_a > 0 else 0
            
            FrequentlyBoughtTogether.objects.update_or_create(
                primary_product_id=product_a,
                related_product_id=product_b,
                defaults={
                    'purchase_count': count,
                    'confidence_score': confidence
                }
            )
