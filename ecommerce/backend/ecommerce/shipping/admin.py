from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import (
    ShippingMethod, ShippingRate, Shipment,
    ShipmentTrackingEvent, DeliveryAgent,
    DeliveryAssignment, DeliveryZone
)


class ShippingRateInline(admin.TabularInline):
    model = ShippingRate
    extra = 0


@admin.register(ShippingMethod)
class ShippingMethodAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'provider', 'base_cost',
        'estimated_delivery_days_min', 'estimated_delivery_days_max',
        'is_active', 'display_order'
    ]
    list_filter = ['provider', 'is_active']
    search_fields = ['name', 'description']
    inlines = [ShippingRateInline]


@admin.register(ShippingRate)
class ShippingRateAdmin(admin.ModelAdmin):
    list_display = [
        'shipping_method', 'zone_name',
        'weight_min', 'weight_max', 'cost', 'is_active'
    ]
    list_filter = ['is_active', 'created_at']
    search_fields = ['zone_name', 'shipping_method__name']
    autocomplete_fields = ['shipping_method']


class ShipmentTrackingEventInline(admin.TabularInline):
    model = ShipmentTrackingEvent
    extra = 0
    readonly_fields = ['created_at']


@admin.register(Shipment)
class ShipmentAdmin(admin.ModelAdmin):
    list_display = [
        'tracking_number', 'order',
        'shipping_method', 'status', 'created_at'
    ]
    list_filter = ['status', 'shipping_method', 'created_at']
    search_fields = [
        'tracking_number', 'order__order_number'
    ]
    autocomplete_fields = ['order', 'order_item', 'shipping_method']
    inlines = [ShipmentTrackingEventInline]
    date_hierarchy = 'created_at'
    
    actions = [
        'create_label', 'mark_as_shipped',
        'mark_as_delivered', 'mark_as_in_transit'
    ]
    
    @admin.action(description=_('Mark as in transit'))
    def mark_as_in_transit(self, request, queryset):
        queryset.update(status='in_transit')
    
    @admin.action(description=_('Mark as shipped'))
    def mark_as_shipped(self, request, queryset):
        from django.utils import timezone
        queryset.update(
            status='shipped',
            shipped_at=timezone.now()
        )
    
    @admin.action(description=_('Mark as delivered'))
    def mark_as_delivered(self, request, queryset):
        from django.utils import timezone
        queryset.update(
            status='delivered',
            delivered_at=timezone.now()
        )
    
    @admin.action(description=_('Create shipping label'))
    def create_label(self, request, queryset):
        # Placeholder for shipping label generation
        queryset.update(status='label_created')


@admin.register(ShipmentTrackingEvent)
class ShipmentTrackingEventAdmin(admin.ModelAdmin):
    list_display = [
        'shipment', 'event_description', 'location', 'event_timestamp'
    ]
    list_filter = ['event_timestamp', 'created_at']
    search_fields = [
        'shipment__tracking_number', 'event_description', 'location'
    ]
    autocomplete_fields = ['shipment']
    date_hierarchy = 'event_timestamp'


@admin.register(DeliveryAgent)
class DeliveryAgentAdmin(admin.ModelAdmin):
    list_display = [
        'employee_id', 'user', 'vehicle_type',
        'status', 'total_deliveries', 'rating', 'is_active'
    ]
    list_filter = ['status', 'vehicle_type', 'is_active', 'created_at']
    search_fields = [
        'employee_id', 'user__email', 'user__first_name', 'user__last_name'
    ]
    autocomplete_fields = ['user']
    
    actions = ['set_available', 'set_offline']
    
    @admin.action(description=_('Set as available'))
    def set_available(self, request, queryset):
        queryset.update(status='available')
    
    @admin.action(description=_('Set as offline'))
    def set_offline(self, request, queryset):
        queryset.update(status='offline')


@admin.register(DeliveryAssignment)
class DeliveryAssignmentAdmin(admin.ModelAdmin):
    list_display = [
        'shipment', 'delivery_agent', 'status',
        'assigned_at', 'delivered_at'
    ]
    list_filter = ['status', 'assigned_at']
    search_fields = [
        'shipment__tracking_number', 'delivery_agent__employee_id'
    ]
    autocomplete_fields = ['shipment', 'delivery_agent']
    
    actions = [
        'accept_assignment', 'mark_as_picked_up',
        'mark_as_in_transit', 'mark_as_delivered'
    ]
    
    @admin.action(description=_('Accept assignment'))
    def accept_assignment(self, request, queryset):
        from django.utils import timezone
        queryset.filter(status='assigned').update(
            status='accepted',
            accepted_at=timezone.now()
        )
    
    @admin.action(description=_('Mark as picked up'))
    def mark_as_picked_up(self, request, queryset):
        from django.utils import timezone
        queryset.filter(status='accepted').update(
            status='picked_up',
            picked_up_at=timezone.now()
        )
    
    @admin.action(description=_('Mark as in transit'))
    def mark_as_in_transit(self, request, queryset):
        queryset.filter(status='picked_up').update(status='in_transit')
    
    @admin.action(description=_('Mark as delivered'))
    def mark_as_delivered(self, request, queryset):
        from django.utils import timezone
        queryset.filter(status='in_transit').update(
            status='delivered',
            delivered_at=timezone.now()
        )


@admin.register(DeliveryZone)
class DeliveryZoneAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'base_delivery_fee',
        'estimated_delivery_time_min', 'estimated_delivery_time_max',
        'is_active'
    ]
    search_fields = ['name', 'description']
    list_filter = ['is_active', 'created_at']
