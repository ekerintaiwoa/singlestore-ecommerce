from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from .models import UserAddress, UserPaymentMethod

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model"""
    full_name = serializers.CharField(read_only=True)
    
    class Meta:
        model = User
        fields = [
            'id', 'email', 'username', 'first_name', 'last_name',
            'full_name', 'phone_number', 'profile_image', 'date_of_birth',
            'user_type', 'address', 'city', 'state', 'country',
            'postal_code', 'latitude', 'longitude',
            'preferred_language', 'preferred_currency',
            'is_email_verified', 'is_phone_verified',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'email', 'is_email_verified', 'is_phone_verified',
            'created_at', 'updated_at'
        ]


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration"""
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password]
    )
    password_confirm = serializers.CharField(write_only=True, required=True)
    
    class Meta:
        model = User
        fields = [
            'email', 'username', 'password', 'password_confirm',
            'first_name', 'last_name', 'phone_number', 'user_type'
        ]
    
    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError(
                {"password": "Password fields didn't match."}
            )
        return attrs
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(**validated_data)
        return user


class UserLoginSerializer(serializers.Serializer):
    """Serializer for user login"""
    email = serializers.EmailField(required=True)
    password = serializers.CharField(required=True, write_only=True)


class UserProfileUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating user profile"""
    
    class Meta:
        model = User
        fields = [
            'first_name', 'last_name', 'phone_number',
            'profile_image', 'date_of_birth',
            'address', 'city', 'state', 'country',
            'postal_code', 'preferred_language', 'preferred_currency'
        ]


class ChangePasswordSerializer(serializers.Serializer):
    """Serializer for password change"""
    old_password = serializers.CharField(required=True, write_only=True)
    new_password = serializers.CharField(
        required=True,
        write_only=True,
        validators=[validate_password]
    )
    new_password_confirm = serializers.CharField(required=True, write_only=True)
    
    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError(
                {"new_password": "Password fields didn't match."}
            )
        return attrs


class UserAddressSerializer(serializers.ModelSerializer):
    """Serializer for UserAddress model"""
    
    class Meta:
        model = UserAddress
        fields = [
            'id', 'address_type', 'address_line_1', 'address_line_2',
            'city', 'state', 'country', 'postal_code', 'phone_number',
            'latitude', 'longitude', 'is_default', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class UserPaymentMethodSerializer(serializers.ModelSerializer):
    """Serializer for UserPaymentMethod model"""
    
    class Meta:
        model = UserPaymentMethod
        fields = [
            'id', 'payment_type', 'card_last_four', 'card_brand',
            'paypal_email', 'is_default', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'card_last_four', 'card_brand',
            'created_at', 'updated_at'
        ]




class UserDashboardSerializer(serializers.ModelSerializer):
    """Serializer for user dashboard data"""
    total_orders = serializers.SerializerMethodField()
    pending_orders = serializers.SerializerMethodField()
    wishlist_count = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = [
            'id', 'email', 'full_name', 'profile_image',
            'total_orders', 'pending_orders',
            'wishlist_count'
        ]
    
    def get_total_orders(self, obj):
        return obj.orders.count()
    
    def get_pending_orders(self, obj):
        from orders.models import Order
        return obj.orders.filter(
            status__in=['pending', 'confirmed', 'processing', 'shipped']
        ).count()
    
    def get_wishlist_count(self, obj):
        return obj.wishlist_items.count()
    
