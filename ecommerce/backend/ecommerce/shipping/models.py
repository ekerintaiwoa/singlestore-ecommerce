from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.validators import MinValueValidator, MaxValueValidator


class ShippingMethod(models.Model):
    """Shipping methods available"""
    
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    
    # Provider
    provider = models.CharField(
        max_length=50,
        choices=[
            ('fedex', _('FedEx')),
            ('ups', _('UPS')),
            ('usps', _('USPS')),
            ('dhl', _('DHL')),
            ('local', _('Local Delivery')),
            ('in_house', _('In-House Delivery')),
        ]
    )
    
    # Pricing
    base_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00
    )
    cost_per_kg = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00
    )
    free_shipping_threshold = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        blank=True,
        null=True
    )
    
    # Delivery time
    estimated_delivery_days_min = models.PositiveIntegerField(default=3)
    estimated_delivery_days_max = models.PositiveIntegerField(default=7)
    
    # Settings
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)
    
    # Coverage
    available_countries = models.JSONField(
        default=list,
        blank=True,
        help_text="List of country codes where this method is available"
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'shipping_methods'
        ordering = ['display_order', 'name']
        verbose_name = _('Shipping Method')
        verbose_name_plural = _('Shipping Methods')
    
    def __str__(self):
        return self.name


class ShippingRate(models.Model):
    """Shipping rates based on zone and weight"""
    
    shipping_method = models.ForeignKey(
        ShippingMethod,
        on_delete=models.CASCADE,
        related_name='rates'
    )
    
    # Zone
    zone_name = models.CharField(max_length=100)
    countries = models.JSONField(default=list)
    regions = models.JSONField(default=list, blank=True)
    postal_codes = models.JSONField(default=list, blank=True)
    
    # Weight range
    weight_min = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0.00
    )
    weight_max = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=999.00
    )
    
    # Cost
    cost = models.DecimalField(max_digits=10, decimal_places=2)
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'shipping_rates'
        verbose_name = _('Shipping Rate')
        verbose_name_plural = _('Shipping Rates')
    
    def __str__(self):
        return f"{self.shipping_method.name} - {self.zone_name}"


class Shipment(models.Model):
    """Shipment tracking for orders"""
    
    class ShipmentStatus(models.TextChoices):
        PENDING = 'pending', _('Pending')
        LABEL_CREATED = 'label_created', _('Label Created')
        PICKED_UP = 'picked_up', _('Picked Up')
        IN_TRANSIT = 'in_transit', _('In Transit')
        OUT_FOR_DELIVERY = 'out_for_delivery', _('Out for Delivery')
        DELIVERED = 'delivered', _('Delivered')
        FAILED = 'failed', _('Failed Delivery')
        RETURNED = 'returned', _('Returned')
    
    # Order reference
    order = models.ForeignKey(
        'orders.Order',
        on_delete=models.CASCADE,
        related_name='shipments'
    )
    order_item = models.ForeignKey(
        'orders.OrderItem',
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name='shipments'
    )
    
    # Shipping method
    shipping_method = models.ForeignKey(
        ShippingMethod,
        on_delete=models.SET_NULL,
        blank=True,
        null=True
    )
    
    # Tracking
    tracking_number = models.CharField(max_length=100, blank=True, null=True)
    tracking_url = models.URLField(blank=True, null=True)
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=ShipmentStatus.choices,
        default=ShipmentStatus.PENDING
    )
    
    # Addresses
    ship_from = models.JSONField()
    ship_to = models.JSONField()
    
    # Package details
    weight = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        blank=True,
        null=True
    )
    dimensions = models.JSONField(default=dict, blank=True)
    package_count = models.PositiveIntegerField(default=1)
    
    # Cost
    shipping_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00
    )
    
    # Label
    label_url = models.URLField(blank=True, null=True)
    label_data = models.TextField(blank=True, null=True)
    
    # Estimated delivery
    estimated_delivery_date = models.DateTimeField(blank=True, null=True)
    
    # Actual delivery
    shipped_at = models.DateTimeField(blank=True, null=True)
    delivered_at = models.DateTimeField(blank=True, null=True)
    
    # Delivery confirmation
    delivered_to = models.CharField(max_length=255, blank=True, null=True)
    delivery_photo = models.URLField(blank=True, null=True)
    delivery_signature = models.URLField(blank=True, null=True)
    
    # Notes
    notes = models.TextField(blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'shipments'
        ordering = ['-created_at']
        verbose_name = _('Shipment')
        verbose_name_plural = _('Shipments')
    
    def __str__(self):
        return f"Shipment {self.tracking_number or self.id} - {self.status}"


class ShipmentTrackingEvent(models.Model):
    """Individual tracking events for shipments"""
    
    shipment = models.ForeignKey(
        Shipment,
        on_delete=models.CASCADE,
        related_name='tracking_events'
    )
    
    # Event details
    event_code = models.CharField(max_length=50)
    event_description = models.CharField(max_length=255)
    
    # Location
    location = models.CharField(max_length=255, blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    state = models.CharField(max_length=100, blank=True, null=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    postal_code = models.CharField(max_length=20, blank=True, null=True)
    
    # Timestamp from carrier
    event_timestamp = models.DateTimeField()
    
    # Raw data
    raw_data = models.JSONField(default=dict, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'shipment_tracking_events'
        ordering = ['-event_timestamp']
        verbose_name = _('Shipment Tracking Event')
        verbose_name_plural = _('Shipment Tracking Events')
    
    def __str__(self):
        return f"{self.shipment.tracking_number} - {self.event_description}"


class DeliveryAgent(models.Model):
    """In-house delivery agents"""
    
    class AgentStatus(models.TextChoices):
        AVAILABLE = 'available', _('Available')
        BUSY = 'busy', _('Busy')
        OFFLINE = 'offline', _('Offline')
        ON_BREAK = 'on_break', _('On Break')
    
    user = models.OneToOneField(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='delivery_agent_profile'
    )
    
    # Agent details
    employee_id = models.CharField(max_length=50, unique=True)
    vehicle_type = models.CharField(
        max_length=50,
        choices=[
            ('bicycle', _('Bicycle')),
            ('motorcycle', _('Motorcycle')),
            ('car', _('Car')),
            ('van', _('Van')),
            ('truck', _('Truck')),
        ]
    )
    vehicle_number = models.CharField(max_length=50, blank=True, null=True)
    
    # Status
    status = models.CharField(
        max_length=20,
        choices=AgentStatus.choices,
        default=AgentStatus.OFFLINE
    )
    
    # Location (for real-time tracking)
    current_latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        blank=True,
        null=True
    )
    current_longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        blank=True,
        null=True
    )
    location_updated_at = models.DateTimeField(blank=True, null=True)
    
    # Service area
    service_area = models.JSONField(
        default=dict,
        blank=True,
        help_text="Service area coordinates or postal codes"
    )
    
    # Performance
    total_deliveries = models.PositiveIntegerField(default=0)
    rating = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        default=5.00
    )
    
    # Documents
    license_number = models.CharField(max_length=100, blank=True, null=True)
    documents = models.JSONField(default=list, blank=True)
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'delivery_agents'
        verbose_name = _('Delivery Agent')
        verbose_name_plural = _('Delivery Agents')
    
    def __str__(self):
        return f"{self.employee_id} - {self.user.full_name}"


class DeliveryAssignment(models.Model):
    """Assignments of deliveries to agents"""
    
    class AssignmentStatus(models.TextChoices):
        ASSIGNED = 'assigned', _('Assigned')
        ACCEPTED = 'accepted', _('Accepted')
        PICKED_UP = 'picked_up', _('Picked Up')
        IN_TRANSIT = 'in_transit', _('In Transit')
        DELIVERED = 'delivered', _('Delivered')
        FAILED = 'failed', _('Failed')
        CANCELLED = 'cancelled', _('Cancelled')
    
    shipment = models.OneToOneField(
        Shipment,
        on_delete=models.CASCADE,
        related_name='delivery_assignment'
    )
    delivery_agent = models.ForeignKey(
        DeliveryAgent,
        on_delete=models.CASCADE,
        related_name='assignments'
    )
    
    status = models.CharField(
        max_length=20,
        choices=AssignmentStatus.choices,
        default=AssignmentStatus.ASSIGNED
    )
    
    # Estimated times
    estimated_pickup_time = models.DateTimeField(blank=True, null=True)
    estimated_delivery_time = models.DateTimeField(blank=True, null=True)
    
    # Actual times
    assigned_at = models.DateTimeField(auto_now_add=True)
    accepted_at = models.DateTimeField(blank=True, null=True)
    picked_up_at = models.DateTimeField(blank=True, null=True)
    delivered_at = models.DateTimeField(blank=True, null=True)
    
    # Delivery details
    delivery_notes = models.TextField(blank=True, null=True)
    customer_signature = models.URLField(blank=True, null=True)
    delivery_photo = models.URLField(blank=True, null=True)
    
    # Rating
    customer_rating = models.PositiveSmallIntegerField(
        blank=True,
        null=True,
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    customer_feedback = models.TextField(blank=True, null=True)
    
    class Meta:
        db_table = 'delivery_assignments'
        ordering = ['-assigned_at']
        verbose_name = _('Delivery Assignment')
        verbose_name_plural = _('Delivery Assignments')
    
    def __str__(self):
        return f"{self.shipment.tracking_number} - {self.delivery_agent.employee_id}"


class DeliveryZone(models.Model):
    """Delivery zones for in-house delivery"""
    
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    
    # Zone boundaries (GeoJSON or coordinate list)
    boundaries = models.JSONField()
    
    # Delivery settings
    base_delivery_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00
    )
    minimum_order_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00
    )
    free_delivery_threshold = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        blank=True,
        null=True
    )
    
    # Time settings
    estimated_delivery_time_min = models.PositiveIntegerField(default=30)
    estimated_delivery_time_max = models.PositiveIntegerField(default=60)
    
    # Operating hours
    operating_hours = models.JSONField(default=dict, blank=True)
    
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'delivery_zones'
        verbose_name = _('Delivery Zone')
        verbose_name_plural = _('Delivery Zones')
    
    def __str__(self):
        return self.name
