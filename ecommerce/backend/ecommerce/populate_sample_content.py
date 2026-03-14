import os
import django
import random
from decimal import Decimal
from django.utils.text import slugify

# Setup Django Environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecommerce.settings')
django.setup()

from products.models import ProductCategory
from services.models import ServiceCategory, ServiceProvider, Service
from advertisements.models import AdCategory, Advertisement
from accounts.models import User

def create_product_categories():
    print("Creating Product Categories...")
    cats = [
        {'name': 'Electronics', 'icon': '🔌'},
        {'name': 'Fashion', 'icon': '👕'},
        {'name': 'Home & Garden', 'icon': '🏠'},
        {'name': 'Sports', 'icon': '⚽'},
        {'name': 'Books', 'icon': '📚'},
        {'name': 'Health & Beauty', 'icon': '💄'},
        {'name': 'Toys', 'icon': '🧸'},
        {'name': 'Automotive', 'icon': '🚗'}
    ]
    for i, cat in enumerate(cats):
        ProductCategory.objects.get_or_create(
            name=cat['name'],
            defaults={
                'slug': slugify(cat['name']),
                'icon': cat['icon'],
                'display_order': i,
                'is_active': True
            }
        )
    print("Product Categories complete.")

def create_services():
    print("Creating Services...")
    # Get or create an admin user to own providers
    admin_user, created = User.objects.get_or_create(
        email="service_admin@example.com",
        defaults={"username": "service_admin", "first_name": "Service", "last_name": "Admin", "is_active": True}
    )

    cats = [
        {'name': 'Electrician', 'icon': 'electrician'},
        {'name': 'Plumber', 'icon': 'plumber'},
        {'name': 'Cleaner', 'icon': 'cleaner'},
        {'name': 'Tutor', 'icon': 'tutor'},
    ]
    
    cat_objs = []
    for cat in cats:
        obj, _ = ServiceCategory.objects.get_or_create(
            name=cat['name'],
            defaults={'slug': slugify(cat['name']), 'icon': cat['icon'], 'is_active': True}
        )
        cat_objs.append(obj)
        
    providers_data = [
        ("Sparky Electricals", "Expert electrical repairs and installations.", cat_objs[0]),
        ("Aqua Pipe Plumbers", "24/7 plumbing services for your home.", cat_objs[1]),
        ("Spotless Home Cleaning", "Deep cleaning and maid services.", cat_objs[2]),
        ("Math & Science Tutors", "Private tutoring for high school students.", cat_objs[3]),
        ("Handy Andy Repairs", "General handyman and minor electrical fixes.", cat_objs[0])
    ]
    
    for i, (name, desc, main_cat) in enumerate(providers_data):
        # We need a unique user per provider since it's a OneToOne field
        provider_user, _ = User.objects.get_or_create(
            email=f"provider_{i}@example.com",
            defaults={"username": f"provider_{i}", "is_active": True}
        )

        provider, created = ServiceProvider.objects.get_or_create(
            business_name=name,
            defaults={
                'user': provider_user,
                'slug': slugify(name),
                'description': desc,
                'short_description': desc,
                'business_email': f"contact@{slugify(name)}.com",
                'business_phone': f"+491510000{i}{i}",
                'address': f"{i+10} Main St",
                'city': 'Hamburg',
                'state': 'Hamburg',
                'country': 'Germany',
                'postal_code': f"200{i}9",
                'is_verified': True,
                'status': 'active',
                'rating': Decimal(str(round(random.uniform(4.0, 5.0), 1))),
                'total_reviews': random.randint(10, 150),
                'base_price': Decimal(str(random.randint(40, 120))),
                'years_of_experience': random.randint(2, 15)
            }
        )
        if created:
            provider.categories.add(main_cat)
            
            # Create a generic service for this provider
            Service.objects.get_or_create(
                provider=provider,
                name=f"Standard {main_cat.name} Service",
                defaults={
                    'slug': slugify(f"standard-{main_cat.name}-service-{provider.id}"),
                    'description': f"Basic {main_cat.name.lower()} service call out.",
                    'category': main_cat,
                    'price': provider.base_price,
                    'is_active': True
                }
            )
            
    print("Services complete.")

def create_ads():
    print("Creating Ads...")
    admin_user, _ = User.objects.get_or_create(
        email="ad_admin@example.com",
        defaults={"username": "ad_admin", "is_active": True}
    )

    cats = ['Real Estate', 'Vehicles', 'Jobs', 'Electronics For Sale']
    cat_objs = []
    for cat in cats:
        obj, _ = AdCategory.objects.get_or_create(
            name=cat,
            defaults={'slug': slugify(cat), 'is_active': True}
        )
        cat_objs.append(obj)

    from django.utils import timezone
    from datetime import timedelta
    now = timezone.now()
    end = now + timedelta(days=30)
    
    ads_data = [
        ("Luxury Apartment in Altona", "Beautiful 3-bedroom apartment with balcony.", cat_objs[0], "500000"),
        ("Used BMW 3 Series", "Excellent condition, 2018 model, low mileage.", cat_objs[1], "22000"),
        ("Senior React Developer", "Looking for 5+ years experience. Remote work.", cat_objs[2], "0"),
        ("iPhone 13 Pro Max", "Like new, battery 95%, with original box.", cat_objs[3], "650"),
        ("Office Space for Rent", "Mitte district, 100sqm, fully furnished.", cat_objs[0], "1500")
    ]
    
    for i, (title, desc, cat, price) in enumerate(ads_data):
        Advertisement.objects.get_or_create(
            title=title,
            defaults={
                'slug': slugify(title),
                'advertiser': admin_user,
                'description': desc,
                'category': cat,
                'ad_type': 'classified',
                'target_url': f"https://example.com/ad/{i}",
                'price': Decimal(price),
                'status': 'active',
                'start_date': now,
                'end_date': end,
                'is_featured': i % 2 == 0, # alternate featured
                'impressions': random.randint(100, 5000),
                'clicks': random.randint(10, 500)
            }
        )
    print("Ads complete.")

if __name__ == "__main__":
    create_product_categories()
    create_services()
    create_ads()
    print("Sample data population completed successfully!")
