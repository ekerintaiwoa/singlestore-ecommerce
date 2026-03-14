from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path('register/', views.UserRegistrationView.as_view(), name='register'),
    path('login/', views.UserLoginView.as_view(), name='login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),
    path('token/refresh/', views.TokenRefreshView.as_view(), name='token-refresh'),
    
    # User Profile
    path('profile/', views.UserProfileView.as_view(), name='profile'),
    path('profile/update/', views.UserProfileUpdateView.as_view(), name='profile-update'),
    path('change-password/', views.ChangePasswordView.as_view(), name='change-password'),
    
    # Dashboard
    path('dashboard/', views.UserDashboardView.as_view(), name='dashboard'),
    
    # Addresses
    path('addresses/', views.UserAddressListCreateView.as_view(), name='addresses'),
    path('addresses/<int:pk>/', views.UserAddressDetailView.as_view(), name='address-detail'),
    
    # Payment Methods
    path('payment-methods/', views.UserPaymentMethodListCreateView.as_view(), name='payment-methods'),
    path('payment-methods/<int:pk>/', views.UserPaymentMethodDetailView.as_view(), name='payment-method-detail'),
    
]
