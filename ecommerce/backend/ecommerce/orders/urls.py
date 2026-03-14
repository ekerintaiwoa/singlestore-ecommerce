from django.urls import path
from . import views

urlpatterns = [
    # Cart
    path('cart/', views.CartView.as_view(), name='cart'),
    path('cart/add/', views.AddToCartView.as_view(), name='cart-add'),
    path('cart/update/<int:item_id>/', views.UpdateCartItemView.as_view(), name='cart-update'),
    path('cart/remove/<int:item_id>/', views.RemoveFromCartView.as_view(), name='cart-remove'),
    path('cart/clear/', views.ClearCartView.as_view(), name='cart-clear'),
    
    # Orders
    path('', views.OrderListView.as_view(), name='orders'),
    path('create/', views.OrderCreateView.as_view(), name='order-create'),
    path('<str:order_number>/', views.OrderDetailView.as_view(), name='order-detail'),
    path('<str:order_number>/cancel/', views.OrderCancelView.as_view(), name='order-cancel'),
    
    # Checkout
    path('checkout/summary/', views.CheckoutSummaryView.as_view(), name='checkout-summary'),
    
    # Coupons
    path('coupons/', views.CouponListView.as_view(), name='coupons'),
    path('coupons/validate/', views.CouponValidateView.as_view(), name='coupon-validate'),
]
