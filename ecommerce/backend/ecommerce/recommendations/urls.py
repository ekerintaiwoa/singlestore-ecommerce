from django.urls import path
from . import views

urlpatterns = [
    # Personalized Recommendations
    path('personalized/', views.PersonalizedRecommendationsView.as_view(), name='personalized-recommendations'),
    path('for-you/', views.RecommendedForYouView.as_view(), name='recommended-for-you'),
    
    # Trending
    path('trending/', views.TrendingProductsView.as_view(), name='trending-products'),
    
    # New Arrivals
    path('new-arrivals/', views.NewArrivalsView.as_view(), name='recommendation-new-arrivals'),
    
    # Similar Products
    path('similar/<int:product_id>/', views.SimilarProductsView.as_view(), name='similar-products'),
    
    # Frequently Bought Together
    path('frequently-bought/<int:product_id>/', views.FrequentlyBoughtTogetherView.as_view(), name='frequently-bought-together'),
    
    # Homepage
    path('homepage/', views.HomePageRecommendationsView.as_view(), name='homepage-recommendations'),
    
    # Interaction Tracking
    path('track/', views.TrackInteractionView.as_view(), name='track-interaction'),
    path('dismiss/', views.DismissRecommendationView.as_view(), name='dismiss-recommendation'),
]
