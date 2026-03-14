import random
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from accounts.models import UserAddress
from vendors.models import VendorCategory, Vendor
from products.models import ProductCategory, Product, ProductImage
from orders.models import Coupon

User = get_user_model()


class Command(BaseCommand):
    help = 'Populate the database with sample vendors and products'

    def handle(self, *args, **kwargs):
        self.stdout.write('Creating sample data...')
        
        # Create vendor categories
        self.create_vendor_categories()
        
        # Create product categories
        self.create_product_categories()
        
        # Create sample users and vendors
        self.create_vendors()
        
        # Create sample products
        self.create_products()
        
        # Create sample coupons
        self.create_coupons()
        
        self.stdout.write(self.style.SUCCESS('Sample data created successfully!'))
    
    def create_vendor_categories(self):
        self.stdout.write('Creating vendor categories...')
        
        categories = [
            {
                'name': 'Restaurants',
                'slug': 'restaurants',
                'description': 'Delicious food from local restaurants',
            },
            {
                'name': 'Electronics',
                'slug': 'electronics',
                'description': 'Latest gadgets and electronic devices',
            },
            {
                'name': 'Fashion',
                'slug': 'fashion',
                'description': 'Trendy clothing and accessories',
            },
            {
                'name': 'Home & Garden',
                'slug': 'home-garden',
                'description': 'Everything for your home and garden',
            },
            {
                'name': 'Beauty & Health',
                'slug': 'beauty-health',
                'description': 'Beauty products and health essentials',
            },
            {
                'name': 'Sports & Outdoors',
                'slug': 'sports-outdoors',
                'description': 'Sports equipment and outdoor gear',
            },
            {
                'name': 'Books & Media',
                'slug': 'books-media',
                'description': 'Books, movies, music, and more',
            },
            {
                'name': 'Toys & Games',
                'slug': 'toys-games',
                'description': 'Fun for kids and adults alike',
            },
        ]
        
        for cat_data in categories:
            VendorCategory.objects.get_or_create(
                slug=cat_data['slug'],
                defaults=cat_data
            )
        
        self.stdout.write(f'Created {len(categories)} vendor categories')
    
    def create_product_categories(self):
        self.stdout.write('Creating product categories...')
        
        categories = [
            # Electronics
            {'name': 'Smartphones', 'slug': 'smartphones', 'parent': None},
            {'name': 'Laptops', 'slug': 'laptops', 'parent': None},
            {'name': 'Audio', 'slug': 'audio', 'parent': None},
            {'name': 'Cameras', 'slug': 'cameras', 'parent': None},
            {'name': 'Accessories', 'slug': 'accessories', 'parent': None},
            
            # Fashion
            {'name': 'Men Clothing', 'slug': 'men-clothing', 'parent': None},
            {'name': 'Women Clothing', 'slug': 'women-clothing', 'parent': None},
            {'name': 'Shoes', 'slug': 'shoes', 'parent': None},
            {'name': 'Bags', 'slug': 'bags', 'parent': None},
            {'name': 'Jewelry', 'slug': 'jewelry', 'parent': None},
            
            # Home
            {'name': 'Furniture', 'slug': 'furniture', 'parent': None},
            {'name': 'Kitchen', 'slug': 'kitchen', 'parent': None},
            {'name': 'Decor', 'slug': 'decor', 'parent': None},
            {'name': 'Bedding', 'slug': 'bedding', 'parent': None},
            
            # Food
            {'name': 'Fast Food', 'slug': 'fast-food', 'parent': None},
            {'name': 'Italian', 'slug': 'italian', 'parent': None},
            {'name': 'Asian', 'slug': 'asian', 'parent': None},
            {'name': 'Desserts', 'slug': 'desserts', 'parent': None},
            
            # Beauty
            {'name': 'Skincare', 'slug': 'skincare', 'parent': None},
            {'name': 'Makeup', 'slug': 'makeup', 'parent': None},
            {'name': 'Hair Care', 'slug': 'hair-care', 'parent': None},
            
            # Sports
            {'name': 'Fitness', 'slug': 'fitness', 'parent': None},
            {'name': 'Outdoor', 'slug': 'outdoor', 'parent': None},
            {'name': 'Team Sports', 'slug': 'team-sports', 'parent': None},
        ]
        
        for cat_data in categories:
            ProductCategory.objects.get_or_create(
                slug=cat_data['slug'],
                defaults={
                    'name': cat_data['name'],
                    'slug': cat_data['slug'],
                }
            )
        
        self.stdout.write(f'Created {len(categories)} product categories')
    
    def create_vendors(self):
        self.stdout.write('Creating sample vendors...')
        
        vendors_data = [
            {
                'user_data': {
                    'email': 'techworld@example.com',
                    'username': 'techworld',
                    'first_name': 'Tech',
                    'last_name': 'World',
                    'phone_number': '+1-555-0101',
                    'user_type': 'vendor',
                },
                'vendor_data': {
                    'store_name': 'TechWorld Electronics',
                    'slug': 'techworld-electronics',
                    'description': 'Your one-stop shop for the latest electronics and gadgets. We offer smartphones, laptops, cameras, and accessories at competitive prices.',
                    'short_description': 'Latest electronics and gadgets',
                    'vendor_type': 'business',
                    'business_email': 'support@techworld.com',
                    'business_phone': '+1-555-0101',
                    'website': 'https://techworld.com',
                    'address': '123 Tech Street',
                    'city': 'San Francisco',
                    'state': 'California',
                    'country': 'USA',
                    'postal_code': '94105',
                    'delivery_radius': 50,
                    'minimum_order_amount': 25,
                    'delivery_fee': 5,
                    'free_delivery_threshold': 100,
                    'status': 'active',
                    'is_verified': True,
                    'rating': 4.5,
                    'total_reviews': 128,
                    'total_orders': 542,
                    'logo': 'https://images.unsplash.com/photo-1518770660439-4636190af475?w=200&auto=format&fit=crop&q=60',
                    'banner_image': 'https://images.unsplash.com/photo-1550009158-9ebf69173e03?w=800&auto=format&fit=crop&q=60',
                },
                'categories': ['electronics'],
            },
            {
                'user_data': {
                    'email': 'fashionhub@example.com',
                    'username': 'fashionhub',
                    'first_name': 'Fashion',
                    'last_name': 'Hub',
                    'phone_number': '+1-555-0102',
                    'user_type': 'vendor',
                },
                'vendor_data': {
                    'store_name': 'Fashion Hub',
                    'slug': 'fashion-hub',
                    'description': 'Trendy fashion for men and women. Discover the latest styles in clothing, shoes, bags, and accessories.',
                    'short_description': 'Trendy fashion for everyone',
                    'vendor_type': 'business',
                    'business_email': 'hello@fashionhub.com',
                    'business_phone': '+1-555-0102',
                    'website': 'https://fashionhub.com',
                    'address': '456 Fashion Avenue',
                    'city': 'New York',
                    'state': 'New York',
                    'country': 'USA',
                    'postal_code': '10001',
                    'delivery_radius': 100,
                    'minimum_order_amount': 30,
                    'delivery_fee': 7,
                    'free_delivery_threshold': 75,
                    'status': 'active',
                    'is_verified': True,
                    'rating': 4.3,
                    'total_reviews': 89,
                    'total_orders': 321,
                    'logo': 'https://images.unsplash.com/photo-1445205170230-053b83016050?w=200&auto=format&fit=crop&q=60',
                    'banner_image': 'https://images.unsplash.com/photo-1483985988355-763728e1935b?w=800&auto=format&fit=crop&q=60',
                },
                'categories': ['fashion'],
            },
            {
                'user_data': {
                    'email': 'pizzapalace@example.com',
                    'username': 'pizzapalace',
                    'first_name': 'Pizza',
                    'last_name': 'Palace',
                    'phone_number': '+1-555-0103',
                    'user_type': 'vendor',
                },
                'vendor_data': {
                    'store_name': 'Pizza Palace',
                    'slug': 'pizza-palace',
                    'description': 'Authentic Italian pizza made with fresh ingredients. We offer a variety of pizzas, pasta, and Italian specialties delivered hot to your door.',
                    'short_description': 'Authentic Italian pizza & pasta',
                    'vendor_type': 'restaurant',
                    'business_email': 'order@pizzapalace.com',
                    'business_phone': '+1-555-0103',
                    'website': 'https://pizzapalace.com',
                    'address': '789 Pizza Lane',
                    'city': 'Chicago',
                    'state': 'Illinois',
                    'country': 'USA',
                    'postal_code': '60601',
                    'delivery_radius': 15,
                    'minimum_order_amount': 15,
                    'delivery_fee': 3,
                    'free_delivery_threshold': 40,
                    'status': 'active',
                    'is_verified': True,
                    'rating': 4.7,
                    'total_reviews': 256,
                    'total_orders': 892,
                    'logo': 'https://images.unsplash.com/photo-1513104890138-7c749659a591?w=200&auto=format&fit=crop&q=60',
                    'banner_image': 'https://images.unsplash.com/photo-1513104890138-7c749659a591?w=800&auto=format&fit=crop&q=60',
                },
                'categories': ['restaurants'],
            },
            {
                'user_data': {
                    'email': 'homedecor@example.com',
                    'username': 'homedecor',
                    'first_name': 'Home',
                    'last_name': 'Decor',
                    'phone_number': '+1-555-0104',
                    'user_type': 'vendor',
                },
                'vendor_data': {
                    'store_name': 'Elegant Home Decor',
                    'slug': 'elegant-home-decor',
                    'description': 'Transform your living space with our beautiful home decor items. From furniture to decorative accents, we have everything to make your home beautiful.',
                    'short_description': 'Beautiful home decor items',
                    'vendor_type': 'business',
                    'business_email': 'info@eleganthomedecor.com',
                    'business_phone': '+1-555-0104',
                    'website': 'https://eleganthomedecor.com',
                    'address': '321 Decor Boulevard',
                    'city': 'Los Angeles',
                    'state': 'California',
                    'country': 'USA',
                    'postal_code': '90001',
                    'delivery_radius': 75,
                    'minimum_order_amount': 50,
                    'delivery_fee': 10,
                    'free_delivery_threshold': 150,
                    'status': 'active',
                    'is_verified': True,
                    'rating': 4.4,
                    'total_reviews': 67,
                    'total_orders': 198,
                    'logo': 'https://images.unsplash.com/photo-1586023492125-27b2c045efd7?w=200&auto=format&fit=crop&q=60',
                    'banner_image': 'https://images.unsplash.com/photo-1616486338812-3dadae4b4ace?w=800&auto=format&fit=crop&q=60',
                },
                'categories': ['home-garden'],
            },
            {
                'user_data': {
                    'email': 'beautyglam@example.com',
                    'username': 'beautyglam',
                    'first_name': 'Beauty',
                    'last_name': 'Glam',
                    'phone_number': '+1-555-0105',
                    'user_type': 'vendor',
                },
                'vendor_data': {
                    'store_name': 'Beauty Glam',
                    'slug': 'beauty-glam',
                    'description': 'Premium beauty and skincare products. Discover our collection of makeup, skincare, and hair care products from top brands.',
                    'short_description': 'Premium beauty products',
                    'vendor_type': 'business',
                    'business_email': 'care@beautyglam.com',
                    'business_phone': '+1-555-0105',
                    'website': 'https://beautyglam.com',
                    'address': '555 Beauty Street',
                    'city': 'Miami',
                    'state': 'Florida',
                    'country': 'USA',
                    'postal_code': '33101',
                    'delivery_radius': 60,
                    'minimum_order_amount': 20,
                    'delivery_fee': 4,
                    'free_delivery_threshold': 60,
                    'status': 'active',
                    'is_verified': True,
                    'rating': 4.6,
                    'total_reviews': 145,
                    'total_orders': 432,
                    'logo': 'https://images.unsplash.com/photo-1596462502278-27b2c045efd7?w=200&auto=format&fit=crop&q=60',
                    'banner_image': 'https://images.unsplash.com/photo-1522335789203-aabd1fc54bc9?w=800&auto=format&fit=crop&q=60',
                },
                'categories': ['beauty-health'],
            },
            {
                'user_data': {
                    'email': 'sportszone@example.com',
                    'username': 'sportszone',
                    'first_name': 'Sports',
                    'last_name': 'Zone',
                    'phone_number': '+1-555-0106',
                    'user_type': 'vendor',
                },
                'vendor_data': {
                    'store_name': 'Sports Zone',
                    'slug': 'sports-zone',
                    'description': 'Your destination for sports equipment and outdoor gear. We offer everything from fitness equipment to camping gear.',
                    'short_description': 'Sports equipment & outdoor gear',
                    'vendor_type': 'business',
                    'business_email': 'support@sportszone.com',
                    'business_phone': '+1-555-0106',
                    'website': 'https://sportszone.com',
                    'address': '777 Sports Way',
                    'city': 'Denver',
                    'state': 'Colorado',
                    'country': 'USA',
                    'postal_code': '80201',
                    'delivery_radius': 100,
                    'minimum_order_amount': 35,
                    'delivery_fee': 8,
                    'free_delivery_threshold': 120,
                    'status': 'active',
                    'is_verified': True,
                    'rating': 4.2,
                    'total_reviews': 78,
                    'total_orders': 245,
                    'logo': 'https://images.unsplash.com/photo-1534438327276-14e5300c3a48?w=200&auto=format&fit=crop&q=60',
                    'banner_image': 'https://images.unsplash.com/photo-1517649763962-0c623066013b?w=800&auto=format&fit=crop&q=60',
                },
                'categories': ['sports-outdoors'],
            },
            {
                'user_data': {
                    'email': 'sushimaster@example.com',
                    'username': 'sushimaster',
                    'first_name': 'Sushi',
                    'last_name': 'Master',
                    'phone_number': '+1-555-0107',
                    'user_type': 'vendor',
                },
                'vendor_data': {
                    'store_name': 'Sushi Master',
                    'slug': 'sushi-master',
                    'description': 'Authentic Japanese sushi and Asian cuisine. Fresh ingredients, traditional recipes, and expert chefs bring you the best sushi experience.',
                    'short_description': 'Authentic Japanese sushi',
                    'vendor_type': 'restaurant',
                    'business_email': 'order@sushimaster.com',
                    'business_phone': '+1-555-0107',
                    'website': 'https://sushimaster.com',
                    'address': '888 Sushi Road',
                    'city': 'Seattle',
                    'state': 'Washington',
                    'country': 'USA',
                    'postal_code': '98101',
                    'delivery_radius': 12,
                    'minimum_order_amount': 20,
                    'delivery_fee': 2.50,
                    'free_delivery_threshold': 50,
                    'status': 'active',
                    'is_verified': True,
                    'rating': 4.8,
                    'total_reviews': 312,
                    'total_orders': 1056,
                    'logo': 'https://images.unsplash.com/photo-1579871494447-9811cf80d66c?w=200&auto=format&fit=crop&q=60',
                    'banner_image': 'https://images.unsplash.com/photo-1579584425555-c3ce17fd4351?w=800&auto=format&fit=crop&q=60',
                },
                'categories': ['restaurants'],
            },
            {
                'user_data': {
                    'email': 'bookhaven@example.com',
                    'username': 'bookhaven',
                    'first_name': 'Book',
                    'last_name': 'Haven',
                    'phone_number': '+1-555-0108',
                    'user_type': 'vendor',
                },
                'vendor_data': {
                    'store_name': 'Book Haven',
                    'slug': 'book-haven',
                    'description': 'Your local bookstore with a wide selection of books, magazines, and educational materials. From bestsellers to rare finds.',
                    'short_description': 'Books for every reader',
                    'vendor_type': 'business',
                    'business_email': 'hello@bookhaven.com',
                    'business_phone': '+1-555-0108',
                    'website': 'https://bookhaven.com',
                    'address': '999 Book Street',
                    'city': 'Boston',
                    'state': 'Massachusetts',
                    'country': 'USA',
                    'postal_code': '02101',
                    'delivery_radius': 80,
                    'minimum_order_amount': 15,
                    'delivery_fee': 3.50,
                    'free_delivery_threshold': 45,
                    'status': 'active',
                    'is_verified': True,
                    'rating': 4.5,
                    'total_reviews': 92,
                    'total_orders': 378,
                    'logo': 'https://images.unsplash.com/photo-1495446815901-a7297e633e8d?w=200&auto=format&fit=crop&q=60',
                    'banner_image': 'https://images.unsplash.com/photo-1507842217343-583bb7270b66?w=800&auto=format&fit=crop&q=60',
                },
                'categories': ['books-media'],
            },
        ]
        
        for vendor_info in vendors_data:
            # Create user
            user_data = vendor_info['user_data']
            user, created = User.objects.get_or_create(
                email=user_data['email'],
                defaults={
                    'username': user_data['username'],
                    'first_name': user_data['first_name'],
                    'last_name': user_data['last_name'],
                    'phone_number': user_data['phone_number'],
                    'user_type': user_data['user_type'],
                    'is_active': True,
                }
            )
            
            if created:
                user.set_password('password123')
                user.save()
                self.stdout.write(f'Created user: {user.email}')
            
            # Create vendor
            vendor_data = vendor_info['vendor_data']
            vendor, created = Vendor.objects.get_or_create(
                slug=vendor_data['slug'],
                defaults={
                    'user': user,
                    **vendor_data
                }
            )
            
            # Update vendor images if provided
            if vendor_data.get('logo'):
                vendor.logo = vendor_data['logo']
            if vendor_data.get('banner_image'):
                vendor.banner_image = vendor_data['banner_image']
            vendor.save()
            
            if created:
                # Add categories
                for cat_slug in vendor_info['categories']:
                    try:
                        category = VendorCategory.objects.get(slug=cat_slug)
                        vendor.categories.add(category)
                    except VendorCategory.DoesNotExist:
                        pass
                
                self.stdout.write(f'Created vendor: {vendor.store_name}')
    
    def create_products(self):
        self.stdout.write('Creating sample products...')
        
        products_data = [
            # TechWorld Electronics Products
            {
                'vendor_slug': 'techworld-electronics',
                'category_slug': 'smartphones',
                'products': [
                    {
                        'name': 'iPhone 15 Pro Max',
                        'slug': 'iphone-15-pro-max',
                        'description': 'The most advanced iPhone ever. Featuring A17 Pro chip, titanium design, and revolutionary camera system.',
                        'price': 1199.00,
                        'compare_at_price': 1299.00,
                        'stock_quantity': 25,
                        'sku': 'IPH15PM-001',
                        'is_featured': True,
                        'is_bestseller': True,
                        'featured_image': 'https://images.unsplash.com/photo-1696446701796-da61225697cc?w=500&auto=format&fit=crop&q=60',
                    },
                    {
                        'name': 'Samsung Galaxy S24 Ultra',
                        'slug': 'samsung-galaxy-s24-ultra',
                        'description': 'Experience the future with Galaxy AI. 200MP camera, S Pen, and all-day battery life.',
                        'price': 1299.99,
                        'stock_quantity': 18,
                        'sku': 'SGS24U-001',
                        'is_featured': True,
                        'featured_image': 'https://images.unsplash.com/photo-1610945415295-d9bbf067e59c?w=500&auto=format&fit=crop&q=60',
                    },
                    {
                        'name': 'Google Pixel 8 Pro',
                        'slug': 'google-pixel-8-pro',
                        'description': 'The best of Google. AI-powered camera, 7 years of updates, and pure Android experience.',
                        'price': 999.00,
                        'compare_at_price': 1099.00,
                        'stock_quantity': 15,
                        'sku': 'GP8P-001',
                        'is_bestseller': True,
                        'featured_image': 'https://images.unsplash.com/photo-1598327105666-5b89351aff97?w=500&auto=format&fit=crop&q=60',
                    },
                    {
                        'name': 'AirPods Pro 2',
                        'slug': 'airpods-pro-2',
                        'description': 'Active Noise Cancellation, Transparency mode, and Spatial Audio.',
                        'price': 249.00,
                        'stock_quantity': 50,
                        'sku': 'APP2-001',
                        'is_featured': True,
                        'featured_image': 'https://images.unsplash.com/photo-1600294037681-c80b4cb5b434?w=500&auto=format&fit=crop&q=60',
                    },
                    {
                        'name': 'MacBook Pro 14" M3',
                        'slug': 'macbook-pro-14-m3',
                        'description': 'Supercharged by M3 chip. Incredible performance with all-day battery life.',
                        'price': 1599.00,
                        'stock_quantity': 12,
                        'sku': 'MBP14M3-001',
                        'is_bestseller': True,
                        'featured_image': 'https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=500&auto=format&fit=crop&q=60',
                    },
                    {
                        'name': 'Sony WH-1000XM5',
                        'slug': 'sony-wh-1000xm5',
                        'description': 'Industry-leading noise cancellation with exceptional sound quality.',
                        'price': 399.99,
                        'compare_at_price': 449.99,
                        'stock_quantity': 30,
                        'sku': 'SONY-XM5-001',
                        'is_featured': True,
                        'featured_image': 'https://images.unsplash.com/photo-1618366712010-f4ae9c647dcb?w=500&auto=format&fit=crop&q=60',
                    },
                ]
            },
            # Fashion Hub Products
            {
                'vendor_slug': 'fashion-hub',
                'category_slug': 'men-clothing',
                'products': [
                    {
                        'name': 'Classic Fit Oxford Shirt',
                        'slug': 'classic-fit-oxford-shirt',
                        'description': 'Timeless style with premium cotton. Perfect for office or casual wear.',
                        'price': 49.99,
                        'stock_quantity': 100,
                        'sku': 'CFOS-001',
                        'is_featured': True,
                        'featured_image': 'https://images.unsplash.com/photo-1596755094514-f87e34085b2c?w=500&auto=format&fit=crop&q=60',
                    },
                    {
                        'name': 'Slim Fit Chino Pants',
                        'slug': 'slim-fit-chino-pants',
                        'description': 'Versatile chinos that work for any occasion. Comfortable stretch fabric.',
                        'price': 59.99,
                        'compare_at_price': 79.99,
                        'stock_quantity': 75,
                        'sku': 'SFCP-001',
                        'is_bestseller': True,
                        'featured_image': 'https://images.unsplash.com/photo-1473966968600-fa801b869a1a?w=500&auto=format&fit=crop&q=60',
                    },
                    {
                        'name': 'Leather Jacket',
                        'slug': 'leather-jacket',
                        'description': 'Genuine leather jacket with classic design. A wardrobe essential.',
                        'price': 199.99,
                        'stock_quantity': 25,
                        'sku': 'LJ-001',
                        'is_featured': True,
                        'featured_image': 'https://images.unsplash.com/photo-1551028919-ac76c9028d1e?w=500&auto=format&fit=crop&q=60',
                    },
                ]
            },
            {
                'vendor_slug': 'fashion-hub',
                'category_slug': 'women-clothing',
                'products': [
                    {
                        'name': 'Floral Summer Dress',
                        'slug': 'floral-summer-dress',
                        'description': 'Light and breezy dress perfect for summer days. Beautiful floral print.',
                        'price': 69.99,
                        'stock_quantity': 60,
                        'sku': 'FSD-001',
                        'is_featured': True,
                        'featured_image': 'https://images.unsplash.com/photo-1572804013309-59a88b7e92f1?w=500&auto=format&fit=crop&q=60',
                    },
                    {
                        'name': 'High-Waist Skinny Jeans',
                        'slug': 'high-waist-skinny-jeans',
                        'description': 'Figure-flattering jeans with stretch comfort. Classic blue wash.',
                        'price': 79.99,
                        'compare_at_price': 99.99,
                        'stock_quantity': 80,
                        'sku': 'HWSJ-001',
                        'is_bestseller': True,
                        'featured_image': 'https://images.unsplash.com/photo-1541099649105-f69ad21f3246?w=500&auto=format&fit=crop&q=60',
                    },
                    {
                        'name': 'Cashmere Sweater',
                        'slug': 'cashmere-sweater',
                        'description': 'Luxuriously soft cashmere sweater. Elegant and warm.',
                        'price': 149.99,
                        'stock_quantity': 30,
                        'sku': 'CS-001',
                        'is_featured': True,
                        'featured_image': 'https://images.unsplash.com/photo-1576566588028-4147f3842f27?w=500&auto=format&fit=crop&q=60',
                    },
                ]
            },
            # Pizza Palace Products
            {
                'vendor_slug': 'pizza-palace',
                'category_slug': 'fast-food',
                'products': [
                    {
                        'name': 'Margherita Pizza',
                        'slug': 'margherita-pizza',
                        'description': 'Classic Italian pizza with fresh mozzarella, tomatoes, and basil.',
                        'price': 14.99,
                        'stock_quantity': 999,
                        'sku': 'PIZ-MAR-001',
                        'is_featured': True,
                        'is_bestseller': True,
                        'featured_image': 'https://images.unsplash.com/photo-1574071318508-1cdbab80d002?w=500&auto=format&fit=crop&q=60',
                    },
                    {
                        'name': 'Pepperoni Pizza',
                        'slug': 'pepperoni-pizza',
                        'description': 'Loaded with premium pepperoni and mozzarella cheese.',
                        'price': 16.99,
                        'stock_quantity': 999,
                        'sku': 'PIZ-PEP-001',
                        'is_bestseller': True,
                        'featured_image': 'https://images.unsplash.com/photo-1628840042765-356cda07504e?w=500&auto=format&fit=crop&q=60',
                    },
                    {
                        'name': 'BBQ Chicken Pizza',
                        'slug': 'bbq-chicken-pizza',
                        'description': 'Grilled chicken, BBQ sauce, red onions, and cilantro.',
                        'price': 18.99,
                        'stock_quantity': 999,
                        'sku': 'PIZ-BBQ-001',
                        'is_featured': True,
                        'featured_image': 'https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?w=500&auto=format&fit=crop&q=60',
                    },
                    {
                        'name': 'Spaghetti Carbonara',
                        'slug': 'spaghetti-carbonara',
                        'description': 'Authentic Roman pasta with eggs, cheese, pancetta, and black pepper.',
                        'price': 15.99,
                        'stock_quantity': 999,
                        'sku': 'PAS-CAR-001',
                        'featured_image': 'https://images.unsplash.com/photo-1612874742237-6526221588e3?w=500&auto=format&fit=crop&q=60',
                    },
                    {
                        'name': 'Garlic Bread',
                        'slug': 'garlic-bread',
                        'description': 'Freshly baked bread with garlic butter and herbs.',
                        'price': 5.99,
                        'stock_quantity': 999,
                        'sku': 'SID-GB-001',
                        'is_bestseller': True,
                        'featured_image': 'https://images.unsplash.com/photo-1573140247632-f8fd74997d5c?w=500&auto=format&fit=crop&q=60',
                    },
                ]
            },
            # Elegant Home Decor Products
            {
                'vendor_slug': 'elegant-home-decor',
                'category_slug': 'furniture',
                'products': [
                    {
                        'name': 'Modern Sofa - 3 Seater',
                        'slug': 'modern-sofa-3-seater',
                        'description': 'Contemporary design with premium fabric upholstery. Comfortable and stylish.',
                        'price': 899.99,
                        'compare_at_price': 1199.99,
                        'stock_quantity': 10,
                        'sku': 'FUR-SOF-001',
                        'is_featured': True,
                        'featured_image': 'https://images.unsplash.com/photo-1555041469-a586c61ea9bc?w=500&auto=format&fit=crop&q=60',
                    },
                    {
                        'name': 'Dining Table Set',
                        'slug': 'dining-table-set',
                        'description': 'Solid wood dining table with 6 chairs. Perfect for family gatherings.',
                        'price': 699.99,
                        'stock_quantity': 8,
                        'sku': 'FUR-DIN-001',
                        'is_featured': True,
                        'featured_image': 'https://images.unsplash.com/photo-1617806118233-18e1de247200?w=500&auto=format&fit=crop&q=60',
                    },
                    {
                        'name': 'Floor Lamp - Modern',
                        'slug': 'floor-lamp-modern',
                        'description': 'Sleek modern floor lamp with adjustable brightness.',
                        'price': 129.99,
                        'stock_quantity': 25,
                        'sku': 'DEC-LAM-001',
                        'is_bestseller': True,
                        'featured_image': 'https://images.unsplash.com/photo-1507473885765-e6ed057f782c?w=500&auto=format&fit=crop&q=60',
                    },
                ]
            },
            # Beauty Glam Products
            {
                'vendor_slug': 'beauty-glam',
                'category_slug': 'skincare',
                'products': [
                    {
                        'name': 'Hydrating Face Serum',
                        'slug': 'hydrating-face-serum',
                        'description': 'Deeply hydrating serum with hyaluronic acid. For all skin types.',
                        'price': 45.99,
                        'stock_quantity': 50,
                        'sku': 'SKI-SER-001',
                        'is_featured': True,
                        'featured_image': 'https://images.unsplash.com/photo-1620916566398-39f1143ab7be?w=500&auto=format&fit=crop&q=60',
                    },
                    {
                        'name': 'Vitamin C Moisturizer',
                        'slug': 'vitamin-c-moisturizer',
                        'description': 'Brightening moisturizer with Vitamin C. Reduces dark spots.',
                        'price': 38.99,
                        'compare_at_price': 48.99,
                        'stock_quantity': 45,
                        'sku': 'SKI-VIT-001',
                        'is_bestseller': True,
                        'featured_image': 'https://images.unsplash.com/photo-1556228720-195a672e8a03?w=500&auto=format&fit=crop&q=60',
                    },
                    {
                        'name': 'Anti-Aging Eye Cream',
                        'slug': 'anti-aging-eye-cream',
                        'description': 'Reduces fine lines and dark circles. Gentle formula.',
                        'price': 52.99,
                        'stock_quantity': 35,
                        'sku': 'SKI-EYE-001',
                        'featured_image': 'https://images.unsplash.com/photo-1571781926291-c477ebfd024b?w=500&auto=format&fit=crop&q=60',
                    },
                ]
            },
            {
                'vendor_slug': 'beauty-glam',
                'category_slug': 'makeup',
                'products': [
                    {
                        'name': 'Matte Lipstick Set',
                        'slug': 'matte-lipstick-set',
                        'description': 'Set of 5 long-lasting matte lipsticks in popular shades.',
                        'price': 35.99,
                        'stock_quantity': 60,
                        'sku': 'MAK-LIP-001',
                        'is_featured': True,
                        'featured_image': 'https://images.unsplash.com/photo-1586495777744-4413f21062fa?w=500&auto=format&fit=crop&q=60',
                    },
                    {
                        'name': 'Eyeshadow Palette',
                        'slug': 'eyeshadow-palette',
                        'description': '18-color eyeshadow palette with matte and shimmer shades.',
                        'price': 29.99,
                        'compare_at_price': 39.99,
                        'stock_quantity': 40,
                        'sku': 'MAK-EYE-001',
                        'is_bestseller': True,
                        'featured_image': 'https://images.unsplash.com/photo-1596462502278-27bfdc403348?w=500&auto=format&fit=crop&q=60',
                    },
                ]
            },
            # Sports Zone Products
            {
                'vendor_slug': 'sports-zone',
                'category_slug': 'fitness',
                'products': [
                    {
                        'name': 'Yoga Mat - Premium',
                        'slug': 'yoga-mat-premium',
                        'description': 'Non-slip yoga mat with extra cushioning. Eco-friendly material.',
                        'price': 39.99,
                        'stock_quantity': 100,
                        'sku': 'FIT-YOG-001',
                        'is_bestseller': True,
                        'featured_image': 'https://images.unsplash.com/photo-1601925260368-ae2f83cf8b7f?w=500&auto=format&fit=crop&q=60',
                    },
                    {
                        'name': 'Dumbbell Set - 20kg',
                        'slug': 'dumbbell-set-20kg',
                        'description': 'Adjustable dumbbell set for home workouts. Space-saving design.',
                        'price': 149.99,
                        'compare_at_price': 199.99,
                        'stock_quantity': 20,
                        'sku': 'FIT-DUM-001',
                        'is_featured': True,
                        'featured_image': 'https://images.unsplash.com/photo-1638536532686-d610adfc8e5c?w=500&auto=format&fit=crop&q=60',
                    },
                    {
                        'name': 'Resistance Bands Set',
                        'slug': 'resistance-bands-set',
                        'description': 'Set of 5 resistance bands with different strength levels.',
                        'price': 24.99,
                        'stock_quantity': 80,
                        'sku': 'FIT-RES-001',
                        'featured_image': 'https://images.unsplash.com/photo-1598289431512-b97b0917affc?w=500&auto=format&fit=crop&q=60',
                    },
                ]
            },
            # Sushi Master Products
            {
                'vendor_slug': 'sushi-master',
                'category_slug': 'asian',
                'products': [
                    {
                        'name': 'Salmon Sushi Roll (8 pcs)',
                        'slug': 'salmon-sushi-roll',
                        'description': 'Fresh salmon sushi roll with avocado and cucumber.',
                        'price': 12.99,
                        'stock_quantity': 999,
                        'sku': 'SUS-SAL-001',
                        'is_featured': True,
                        'is_bestseller': True,
                        'featured_image': 'https://images.unsplash.com/photo-1579584425555-c3ce17fd4351?w=500&auto=format&fit=crop&q=60',
                    },
                    {
                        'name': 'Tuna Sashimi (12 pcs)',
                        'slug': 'tuna-sashimi',
                        'description': 'Premium grade tuna sashimi. Fresh and delicious.',
                        'price': 18.99,
                        'stock_quantity': 999,
                        'sku': 'SAS-TUN-001',
                        'is_featured': True,
                        'featured_image': 'https://images.unsplash.com/photo-1534256958597-7fe685cbd745?w=500&auto=format&fit=crop&q=60',
                    },
                    {
                        'name': 'Dragon Roll',
                        'slug': 'dragon-roll',
                        'description': 'Eel and cucumber roll topped with avocado and eel sauce.',
                        'price': 15.99,
                        'stock_quantity': 999,
                        'sku': 'ROL-DRA-001',
                        'is_bestseller': True,
                        'featured_image': 'https://images.unsplash.com/photo-1617196034796-73dfa7b1fd56?w=500&auto=format&fit=crop&q=60',
                    },
                    {
                        'name': 'Miso Soup',
                        'slug': 'miso-soup',
                        'description': 'Traditional Japanese miso soup with tofu and seaweed.',
                        'price': 3.99,
                        'stock_quantity': 999,
                        'sku': 'SOU-MIS-001',
                        'featured_image': 'https://images.unsplash.com/photo-1547592166-23ac45744acd?w=500&auto=format&fit=crop&q=60',
                    },
                ]
            },
            # Book Haven Products
            {
                'vendor_slug': 'book-haven',
                'category_slug': 'books-media',
                'products': [
                    {
                        'name': 'The Great Gatsby - Hardcover',
                        'slug': 'great-gatsby-hardcover',
                        'description': 'F. Scott Fitzgerald\'s classic novel. Collector\'s edition.',
                        'price': 24.99,
                        'compare_at_price': 29.99,
                        'stock_quantity': 30,
                        'sku': 'BOO-GAT-001',
                        'is_featured': True,
                        'featured_image': 'https://images.unsplash.com/photo-1544947950-fa07a98d237f?w=500&auto=format&fit=crop&q=60',
                    },
                    {
                        'name': 'Atomic Habits',
                        'slug': 'atomic-habits',
                        'description': 'James Clear\'s bestselling guide to building good habits.',
                        'price': 19.99,
                        'stock_quantity': 50,
                        'sku': 'BOO-ATO-001',
                        'is_bestseller': True,
                        'featured_image': 'https://images.unsplash.com/photo-1589829085413-56de8ae18c73?w=500&auto=format&fit=crop&q=60',
                    },
                    {
                        'name': '2024 Planner',
                        'slug': '2024-planner',
                        'description': 'Beautifully designed planner for organizing your year.',
                        'price': 14.99,
                        'stock_quantity': 40,
                        'sku': 'STA-PLA-001',
                        'featured_image': 'https://images.unsplash.com/photo-1506784365847-bbad939e9335?w=500&auto=format&fit=crop&q=60',
                    },
                ]
            },
        ]
        
        for vendor_products in products_data:
            try:
                vendor = Vendor.objects.get(slug=vendor_products['vendor_slug'])
                category = ProductCategory.objects.get(slug=vendor_products['category_slug'])
                
                for prod_data in vendor_products['products']:
                    product, created = Product.objects.get_or_create(
                        slug=prod_data['slug'],
                        defaults={
                            'vendor': vendor,
                            'category': category,
                            'name': prod_data['name'],
                            'description': prod_data['description'],
                            'price': prod_data['price'],
                            'compare_at_price': prod_data.get('compare_at_price'),
                            'stock_quantity': prod_data['stock_quantity'],
                            'sku': prod_data['sku'],
                            'status': 'active',
                            'is_featured': prod_data.get('is_featured', False),
                            'is_bestseller': prod_data.get('is_bestseller', False),
                            'stock_status': 'in_stock',
                            'featured_image': prod_data.get('featured_image', ''),
                        }
                    )
                    
                    # Update featured_image if product already exists
                    if not created and prod_data.get('featured_image'):
                        product.featured_image = prod_data['featured_image']
                        product.save()
                    
                    if created:
                        self.stdout.write(f'Created product: {product.name}')
            except (Vendor.DoesNotExist, ProductCategory.DoesNotExist) as e:
                self.stdout.write(self.style.WARNING(f'Skipping products: {e}'))
    
    def create_coupons(self):
        self.stdout.write('Creating sample coupons...')
        
        from django.utils import timezone
        from datetime import timedelta
        
        coupons = [
            {
                'code': 'WELCOME20',
                'description': '20% off your first order',
                'discount_type': 'percentage',
                'discount_value': 20,
                'max_discount_amount': 50,
                'minimum_order_amount': 30,
                'usage_limit': 1000,
                'usage_limit_per_user': 1,
                'start_date': timezone.now(),
                'end_date': timezone.now() + timedelta(days=90),
            },
            {
                'code': 'SAVE10',
                'description': '$10 off orders over $50',
                'discount_type': 'fixed_amount',
                'discount_value': 10,
                'minimum_order_amount': 50,
                'usage_limit': 500,
                'usage_limit_per_user': 3,
                'start_date': timezone.now(),
                'end_date': timezone.now() + timedelta(days=60),
            },
            {
                'code': 'FREESHIP',
                'description': 'Free shipping on all orders',
                'discount_type': 'free_shipping',
                'discount_value': 0,
                'minimum_order_amount': 25,
                'usage_limit': 200,
                'usage_limit_per_user': 5,
                'start_date': timezone.now(),
                'end_date': timezone.now() + timedelta(days=30),
            },
        ]
        
        for coupon_data in coupons:
            Coupon.objects.get_or_create(
                code=coupon_data['code'],
                defaults=coupon_data
            )
        
        self.stdout.write(f'Created {len(coupons)} coupons')
