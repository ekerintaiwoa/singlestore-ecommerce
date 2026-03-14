import random
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from products.models import ProductCategory, Product, ProductImage

User = get_user_model()

class Command(BaseCommand):
    help = 'Populate the database with sample products for a single store'

    def handle(self, *args, **kwargs):
        self.stdout.write('Creating sample data for Single Store...')
        
        # Create product categories
        self.create_product_categories()
        
        # Create sample products
        self.create_products()
        
        self.stdout.write(self.style.SUCCESS('Single store sample data created successfully!'))
    
    def create_product_categories(self):
        self.stdout.write('Creating product categories...')
        
        categories = [
            {'name': 'Electronics', 'slug': 'electronics'},
            {'name': 'Fashion', 'slug': 'fashion'},
            {'name': 'Home & Garden', 'slug': 'home-garden'},
            {'name': 'Sports', 'slug': 'sports'},
            {'name': 'Books', 'slug': 'books'},
        ]
        
        for cat_data in categories:
            ProductCategory.objects.get_or_create(
                slug=cat_data['slug'],
                defaults={'name': cat_data['name']}
            )
        
        self.stdout.write(f'Created {len(categories)} product categories')
    
    def create_products(self):
        self.stdout.write('Creating sample products...')
        
        categories = list(ProductCategory.objects.all())
        
        products_data = [
            {
                'name': 'Wireless Headphones',
                'slug': random.choice(['sony-wh1000xm5', 'bose-700', 'airpods-max']),
                'description': 'Premium noise-cancelling wireless headphones with exceptional sound quality.',
                'price': 349.99,
                'stock_quantity': 50,
                'is_featured': True,
                'category': random.choice(categories),
                'status': 'active',
            },
            {
                'name': 'Smart Watch Ultra',
                'slug': 'smart-watch-ultra',
                'description': 'The ultimate sports watch with advanced health tracking and rugged design.',
                'price': 799.00,
                'stock_quantity': 30,
                'is_featured': True,
                'category': random.choice(categories),
                'status': 'active',
            },
            {
                'name': 'Premium Cotton T-Shirt',
                'slug': 'premium-cotton-tshirt',
                'description': 'Soft, breathable cotton t-shirt perfect for everyday wear.',
                'price': 29.50,
                'stock_quantity': 100,
                'is_bestseller': True,
                'category': random.choice(categories),
                'status': 'active',
            },
            {
                'name': 'Smart Home Dashboard',
                'slug': 'smart-home-dashboard',
                'description': 'Control your entire home from one beautiful touchscreen display.',
                'price': 199.00,
                'stock_quantity': 20,
                'category': random.choice(categories),
                'status': 'active',
            }
        ]
        
        for p_data in products_data:
            Product.objects.get_or_create(
                slug=p_data['slug'],
                defaults=p_data
            )
        
        self.stdout.write(f'Created {len(products_data)} products')
