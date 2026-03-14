# MarketPlace - Multi-Vendor E-Commerce Platform

A comprehensive multi-vendor e-commerce platform built with Django REST Framework backend and React TypeScript frontend.

## Features

### Core Features
- **Multi-Vendor Support**: Vendors can register, create stores, and manage their products
- **Product Management**: Categories, variants, inventory tracking, and pricing
- **Shopping Cart**: Add/remove items, update quantities
- **Order Management**: Order placement, tracking, and history
- **Payment Integration**: Stripe payment gateway with wallet support
- **Shipping & Delivery**: Multiple shipping methods and delivery tracking
- **User Authentication**: JWT-based authentication with role-based access

### ML-Powered Recommendations
- Personalized product recommendations using collaborative filtering
- Trending products based on user interactions
- Frequently bought together suggestions
- Similar products recommendations
- Content-based filtering

### User Features
- User registration and login
- Profile management
- Multiple shipping addresses
- Order history and tracking
- Wishlist functionality
- Favorite stores

### Vendor Features
- Vendor registration and store creation
- Product management dashboard
- Order management for vendor products
- Sales analytics
- Payout management

### Admin Features
- Django Admin panel for managing all entities
- Vendor approval workflow
- Product moderation
- Order management
- Commission configuration

## Tech Stack

### Backend
- **Django 6.0**: Python web framework
- **Django REST Framework**: API development
- **Django Simple JWT**: JWT authentication
- **SQLite**: Database (can be upgraded to PostgreSQL)
- **Stripe**: Payment processing
- **scikit-learn**: ML recommendations

### Frontend
- **React 18**: UI library
- **TypeScript**: Type-safe JavaScript
- **Vite**: Build tool
- **Tailwind CSS**: Styling
- **shadcn/ui**: UI components
- **Axios**: HTTP client
- **React Router**: Routing

## Project Structure

```
ecommerce/
├── backend/
│   └── ecommerce/
│       ├── accounts/          # User authentication and profiles
│       ├── vendors/           # Vendor management
│       ├── products/          # Product catalog
│       ├── orders/            # Order processing
│       ├── payments/          # Payment handling
│       ├── shipping/          # Shipping and delivery
│       ├── recommendations/   # ML recommendation engine
│       └── ecommerce/         # Main Django settings
└── frontend/
    └── src/
        ├── components/        # Reusable components
        ├── pages/             # Page components
        ├── hooks/             # Custom React hooks
        ├── services/          # API services
        ├── types/             # TypeScript types
        └── layouts/           # Layout components
```

## Getting Started

### Backend Setup

1. Navigate to the backend directory:
```bash
cd ecommerce/backend/ecommerce
```

2. Install dependencies:
```bash
pip install django djangorestframework django-cors-headers djangorestframework-simplejwt pillow stripe scikit-learn numpy pandas django-filter
```

3. Run migrations:
```bash
python manage.py migrate
```

4. Create a superuser:
```bash
python manage.py createsuperuser
```

5. Start the development server:
```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000/api/`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd app
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:5173/`

## API Endpoints

### Authentication
- `POST /api/accounts/register/` - User registration
- `POST /api/accounts/login/` - User login
- `GET /api/accounts/profile/` - Get user profile
- `PUT /api/accounts/profile/update/` - Update profile

### Vendors
- `GET /api/vendors/` - List vendors
- `GET /api/vendors/:slug/` - Get vendor details
- `POST /api/vendors/create/` - Create vendor (authenticated)

### Products
- `GET /api/products/` - List products
- `GET /api/products/:slug/` - Get product details
- `POST /api/products/create/` - Create product (vendor only)

### Cart
- `GET /api/orders/cart/` - Get cart
- `POST /api/orders/cart/add/` - Add to cart
- `PUT /api/orders/cart/update/:id/` - Update cart item
- `DELETE /api/orders/cart/remove/:id/` - Remove from cart

### Orders
- `GET /api/orders/` - List orders
- `POST /api/orders/create/` - Create order
- `GET /api/orders/:order_number/` - Get order details

### Payments
- `POST /api/payments/create-intent/` - Create payment intent
- `POST /api/payments/confirm/` - Confirm payment
- `GET /api/payments/wallet/` - Get wallet balance

### Recommendations
- `GET /api/recommendations/homepage/` - Get homepage data
- `GET /api/recommendations/personalized/` - Get personalized recommendations
- `GET /api/recommendations/trending/` - Get trending products

## Environment Variables

### Backend (.env)
```
SECRET_KEY=your-secret-key
DEBUG=True
STRIPE_PUBLISHABLE_KEY=pk_test_your_key
STRIPE_SECRET_KEY=sk_test_your_key
STRIPE_WEBHOOK_SECRET=whsec_your_secret
```

### Frontend (.env)
```
VITE_API_URL=http://localhost:8000/api
```

## ML Recommendation Engine

The platform includes a machine learning-based recommendation system:

1. **Collaborative Filtering**: Recommends products based on similar users' behavior
2. **Content-Based Filtering**: Recommends similar products based on product attributes
3. **Trending Products**: Identifies popular products based on views, cart additions, and purchases
4. **Frequently Bought Together**: Analyzes purchase patterns to suggest complementary products

To generate recommendations:
```python
from recommendations.views import generate_recommendations, calculate_product_similarities

generate_recommendations()  # Generate personalized recommendations
calculate_product_similarities()  # Calculate product similarities
```

## Payment Integration

The platform supports multiple payment methods:
- **Stripe**: Credit/Debit card payments
- **PayPal**: PayPal payments
- **Cash on Delivery**: COD option
- **Wallet**: Internal wallet system for store credit

## Deployment

### Backend Deployment
1. Set `DEBUG=False` in settings.py
2. Configure allowed hosts
3. Set up PostgreSQL database
4. Configure static files
5. Use Gunicorn with Nginx

### Frontend Deployment
1. Build the production bundle:
```bash
npm run build
```
2. Serve the `dist` folder using Nginx or any static file server

## License

MIT License
