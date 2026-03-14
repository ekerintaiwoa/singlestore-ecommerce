from django.urls import path
from . import views

urlpatterns = [
    # Categories
    path('categories/', views.ProductCategoryListView.as_view(), name='product-categories'),
    path('categories/<slug:slug>/', views.ProductCategoryDetailView.as_view(), name='product-category-detail'),
    
    # Products
    path('', views.ProductListView.as_view(), name='products'),
    path('create/', views.ProductCreateView.as_view(), name='product-create'),
    path('search/', views.ProductSearchView.as_view(), name='product-search'),
    path('featured/', views.FeaturedProductsView.as_view(), name='featured-products'),
    path('bestsellers/', views.BestsellerProductsView.as_view(), name='bestseller-products'),
    path('new-arrivals/', views.NewArrivalsView.as_view(), name='new-arrivals'),
    
    # Product Detail
    
    # Wishlist (must come before slug catch-all)
    path('wishlist/', views.WishlistListView.as_view(), name='wishlist'),
    path('wishlist/add/', views.WishlistAddView.as_view(), name='wishlist-add'),
    path('wishlist/remove/<int:product_id>/', views.WishlistRemoveView.as_view(), name='wishlist-remove'),

    # Product Detail and slug-sensitive routes
    path('<slug:slug>/', views.ProductDetailView.as_view(), name='product-detail'),
    path('<slug:slug>/update/', views.ProductUpdateView.as_view(), name='product-update'),
    path('<slug:slug>/delete/', views.ProductDeleteView.as_view(), name='product-delete'),
    path('<slug:slug>/reviews/', views.ProductReviewListView.as_view(), name='product-reviews'),
    path('<slug:slug>/reviews/create/', views.ProductReviewCreateView.as_view(), name='product-review-create'),
    path('<slug:slug>/related/', views.RelatedProductsView.as_view(), name='related-products'),
]
