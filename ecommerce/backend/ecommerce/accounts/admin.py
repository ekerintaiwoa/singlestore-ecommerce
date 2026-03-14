from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from .models import User, UserAddress, UserPaymentMethod


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Custom User Admin"""
    list_display = [
        'email', 'username', 'full_name', 'user_type',
        'is_active', 'is_verified', 'created_at'
    ]
    list_filter = ['user_type', 'is_active', 'is_email_verified', 'created_at']
    search_fields = ['email', 'username', 'first_name', 'last_name', 'phone_number']
    ordering = ['-created_at']
    
    fieldsets = (
        (None, {'fields': ('email', 'username', 'password')}),
        (_('Personal info'), {
            'fields': (
                'first_name', 'last_name', 'phone_number',
                'profile_image', 'date_of_birth'
            )
        }),
        (_('Address'), {
            'fields': (
                'address', 'city', 'state', 'country', 'postal_code',
                'latitude', 'longitude'
            )
        }),
        (_('User Type'), {
            'fields': ('user_type', 'is_email_verified', 'is_phone_verified')
        }),
        (_('Preferences'), {
            'fields': ('preferred_language', 'preferred_currency')
        }),
        (_('Permissions'), {
            'fields': (
                'is_active', 'is_staff', 'is_superuser',
                'groups', 'user_permissions'
            )
        }),
        (_('Important dates'), {
            'fields': ('last_login', 'date_joined', 'created_at', 'updated_at')
        }),
    )
    
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'username', 'password1', 'password2', 'user_type'),
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at', 'last_login', 'date_joined']
    
    @admin.display(description=_('Full Name'))
    def full_name(self, obj):
        return obj.full_name
    
    @admin.display(boolean=True, description=_('Verified'))
    def is_verified(self, obj):
        return obj.is_email_verified


@admin.register(UserAddress)
class UserAddressAdmin(admin.ModelAdmin):
    list_display = [
        'user', 'address_type', 'city', 'state',
        'country', 'is_default', 'is_active'
    ]
    list_filter = ['address_type', 'is_default', 'is_active', 'country']
    search_fields = ['user__email', 'city', 'state', 'postal_code']
    autocomplete_fields = ['user']


@admin.register(UserPaymentMethod)
class UserPaymentMethodAdmin(admin.ModelAdmin):
    list_display = [
        'user', 'payment_type', 'card_brand',
        'card_last_four', 'is_default', 'is_active'
    ]
    list_filter = ['payment_type', 'is_default', 'is_active']
    search_fields = ['user__email', 'card_brand', 'paypal_email']
    autocomplete_fields = ['user']
