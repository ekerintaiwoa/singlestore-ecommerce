import os
import django
import random
from decimal import Decimal
import sys

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')
django.setup()

from django.contrib.auth import get_user_model
from vendors.models import Vendor, VendorCategory
from products.models import Product, ProductCategory
from django.utils.text import slugify

User = get_user_model()

# Hamburg major areas with accurate coordinates
HAMBURG_AREAS = [
    {
        "name": "Altona",
        "lat": 53.5502,
        "lng": 9.9320,
        "store_name": "Altona Fresh Markets",
        "description": "Best local produce in Altona.",
        "address": "Bahrenfelder Str. 123"
    },
    {
        "name": "Eimsbüttel",
        "lat": 53.5755,
        "lng": 9.9575,
        "store_name": "Eimsbüttel Organic",
        "description": "Organic corner store in the heart of Eimsbüttel.",
        "address": "Osterstraße 45"
    },
    {
        "name": "Hamburg-Mitte",
        "lat": 53.5511,
        "lng": 9.9937,
        "store_name": "Downtown Exclusives",
        "description": "Premium goods right in the city center.",
        "address": "Mönckebergstraße 10"
    },
    {
        "name": "Hamburg-Nord",
        "lat": 53.6069,
        "lng": 9.9992,
        "store_name": "Nordic Supplies",
        "description": "Everything you need in Hamburg Nord.",
        "address": "Eppendorfer Landstraße 77"
    },
    {
        "name": "Wandsbek",
        "lat": 53.5719,
        "lng": 10.0683,
        "store_name": "Wandsbek Center Market",
        "description": "Largest variety in Wandsbek.",
        "address": "Wandsbeker Marktstraße 2"
    },
    {
        "name": "Harburg",
        "lat": 53.4613,
        "lng": 9.9831,
        "store_name": "Harburg Hub",
        "description": "South of the Elbe specialties.",
        "address": "Lüneburger Str. 30"
    }
]

PRODUCT_TEMPLATES = [
    ("Artisan Bread", "Freshly baked sourdough", 4.50),
    ("Local Honey", "Harvested from Lüneburger Heide", 8.90),
    ("Elbphilharmonie Mug", "Souvenir coffee mug", 12.00),
    ("Organic Apples", "Altes Land harvest", 3.20),
    ("Fischbrötchen Kit", "Everything for a perfect fish sandwich", 15.50),
    ("Franzbrötchen Box", "Classic Hamburg pastry, box of 4", 6.80),
    ("Speicherstadt Coffee", "Premium roasted coffee beans", 18.90),
    ("Astra Beer Sixpack", "Local favorite beer", 7.50),
    ("Raincoat", "Yellow classic for Hamburg weather", 45.00),
    ("Sailor Cap", "Traditional Elbsegler", 25.00)
]

def generate_sample_data():
    print("Generating Hamburg sample data...")
    
    # Ensure a basic vendor category exists
    v_category, _ = VendorCategory.objects.get_or_create(
        name="Groceries & Local",
        slug="groceries-local",
        defaults={"description": "Local food and daily needs"}
    )
    
    # Ensure a basic product category exists
    p_category, _ = ProductCategory.objects.get_or_create(
        name="Local Specialties",
        slug="local-specialties",
        defaults={"description": "Products specific to the region"}
    )
    
    vendors_created = 0
    products_created = 0
    
    for area in HAMBURG_AREAS:
        email = f"contact@{slugify(area['store_name'])}.com"
        
        # Determine if we need to create the user
        user = User.objects.filter(email=email).first()
        if not user:
            user = User.objects.create_user(
                username=slugify(area['store_name']),
                email=email,
                password="vendorpassword123",
                user_type="vendor"
            )
        
        # Create or update Vendor
        vendor, created = Vendor.objects.update_or_create(
            user=user,
            defaults={
                "store_name": area['store_name'],
                "slug": slugify(area['store_name']),
                "description": area['description'],
                "short_description": area['description'][:100],
                "vendor_type": "retail",
                "business_email": email,
                "business_phone": "+494012345678",
                "address": area['address'],
                "city": "Hamburg",
                "state": "Hamburg",
                "country": "Germany",
                "postal_code": "20000", # placeholder
                "latitude": Decimal(str(area['lat'])),
                "longitude": Decimal(str(area['lng'])),
                "status": "active",
                "is_verified": True,
                "rating": Decimal(str(round(random.uniform(4.0, 5.0), 1))),
            }
        )
        vendor.categories.add(v_category)
        if created:
            vendors_created += 1
            
        # Create 5 random products for this vendor
        selected_products = random.sample(PRODUCT_TEMPLATES, 5)
        
        for p_name, p_desc, p_price in selected_products:
            # unique slug per vendor to avoid collisions
            p_slug = f"{slugify(p_name)}-{vendor.slug}"
            
            product, p_created = Product.objects.update_or_create(
                slug=p_slug,
                defaults={
                    "vendor": vendor,
                    "name": p_name,
                    "description": p_desc,
                    "price": Decimal(str(p_price)),
                    "compare_at_price": Decimal(str(p_price + round(random.uniform(1.0, 5.0), 2))), # Make it look like it's on sale or just a higher compare price
                    "stock_quantity": random.randint(10, 100),
                    "status": "active",
                }
            )
            
            if p_created:
                product.category = p_category
                product.save(update_fields=['category'])
                products_created += 1
                
    print(f"Success! Created {vendors_created} vendors and {products_created} products in Hamburg.")

if __name__ == '__main__':
    generate_sample_data()
