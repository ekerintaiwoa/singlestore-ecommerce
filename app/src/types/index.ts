// User Types
export interface User {
  id: number;
  email: string;
  username: string;
  first_name: string;
  last_name: string;
  full_name: string;
  phone_number?: string;
  phone?: string;
  bio?: string;
  avatar?: string;
  profile_image?: string;
  user_type: 'customer' | 'vendor' | 'admin' | 'delivery';
  address?: string;
  city?: string;
  state?: string;
  country?: string;
  postal_code?: string;
  preferred_language: string;
  preferred_currency: string;
  is_email_verified: boolean;
  created_at: string;
}

export interface UserAddress {
  id: number;
  address_type: 'home' | 'work' | 'other';
  address_line_1: string;
  address_line_2?: string;
  city: string;
  state: string;
  country: string;
  postal_code: string;
  phone_number?: string;
  is_default: boolean;
}


// Product Types
export interface ProductCategory {
  id: number;
  name: string;
  slug: string;
  description?: string;
  image?: string;
  icon?: string;
  children?: ProductCategory[];
}

export interface Product {
  id: number;
  name: string;
  slug: string;
  sku?: string;
  description: string;
  short_description?: string;
  product_type: string;
  category_name?: string;
  price: number;
  compare_at_price?: number;
  discount_percentage: number;
  is_on_sale: boolean;
  is_new?: boolean;
  featured_image?: string;
  rating: number;
  total_reviews: number;
  total_sales?: number;
  stock_status: string;
  is_featured: boolean;
  is_bestseller: boolean;
  is_in_wishlist?: boolean;
}

export interface ProductDetail extends Product {
  category?: ProductCategory;
  stock_quantity: number;
  low_stock_threshold: number;
  has_variants: boolean;
  images: ProductImage[];
  variants: ProductVariant[];
  attributes: ProductAttribute[];
  reviews: ProductReview[];
  weight?: number;
  dimensions?: Record<string, number>;
  tags: string[];
  view_count: number;
}

export interface ProductImage {
  id: number;
  image: string;
  alt_text?: string;
  display_order: number;
  is_primary: boolean;
}

export interface ProductVariant {
  id: number;
  variant_name: string;
  sku?: string;
  price?: number;
  final_price: number;
  price_adjustment?: number;
  stock_quantity: number;
  attributes: Record<string, string>;
  image?: string;
  is_active: boolean;
}

export interface ProductAttribute {
  id: number;
  name: string;
  value: string;
  display_order: number;
}

export interface ProductReview {
  id: number;
  user_name: string;
  user_image?: string;
  rating: number;
  title?: string;
  comment: string;
  images: string[];
  is_verified_purchase: boolean;
  helpful_count: number;
  created_at: string;
}

// Cart Types
export interface CartItem {
  id: number;
  product: number;
  product_name: string;
  product_slug: string;
  product_image?: string;
  variant?: number;
  variant_name?: string;
  quantity: number;
  unit_price: number;
  subtotal: number;
}

export interface Cart {
  id: number;
  items: CartItem[];
  item_count: number;
  subtotal: number;
  discount_amount: number;
  tax_amount: number;
  shipping_amount: number;
  total: number;
  coupon_code?: string;
}

// Order Types
export interface Order {
  id: number;
  order_number: string;
  total: number;
  status: string;
  payment_status: string;
  payment_method: string;
  total_items: number;
  created_at: string;
}

export interface OrderDetail extends Order {
  subtotal: number;
  discount_amount: number;
  tax_amount: number;
  shipping_amount: number;
  shipping_address: Record<string, any>;
  billing_address: Record<string, any>;
  contact_email: string;
  contact_phone: string;
  customer_note?: string;
  coupon_code?: string;
  coupon_discount: number;
  items: OrderItem[];
  status_history: OrderStatusHistory[];
  confirmed_at?: string;
  shipped_at?: string;
  delivered_at?: string;
  cancelled_at?: string;
}

export interface OrderItem {
  id: number;
  product?: number;
  product_name: string;
  product_sku?: string;
  variant_name?: string;
  product_image?: string;
  quantity: number;
  unit_price: number;
  subtotal: number;
  tax_amount: number;
  total: number;
  fulfillment_status: string;
  tracking_number?: string;
  shipped_at?: string;
  delivered_at?: string;
}

export interface OrderStatusHistory {
  id: number;
  status: string;
  previous_status?: string;
  note?: string;
  changed_by_name?: string;
  created_at: string;
}

// Payment Types
export interface PaymentMethod {
  id: string;
  name: string;
  icon: string;
}

export interface Wallet {
  balance: number;
  currency: string;
  transactions: WalletTransaction[];
}

export interface WalletTransaction {
  id: number;
  transaction_type: 'credit' | 'debit';
  source: string;
  amount: number;
  balance_after: number;
  reference_id?: string;
  description?: string;
  created_at: string;
}

// Recommendation Types
export interface HomePageData {
  featured_products: Product[];
  bestsellers: Product[];
  new_arrivals: Product[];
  recommended_for_you?: Product[];
}

// Auth Types
export interface LoginCredentials {
  email: string;
  password: string;
}

export interface RegisterData {
  email: string;
  username: string;
  password: string;
  password_confirm: string;
  first_name?: string;
  last_name?: string;
  phone_number?: string;
  user_type?: string;
}

export interface AuthResponse {
  user: User;
  tokens: {
    access: string;
    refresh: string;
  };
}

// Coupon Types
export interface Coupon {
  id: number;
  code: string;
  description?: string;
  discount_type: 'percentage' | 'fixed_amount' | 'free_shipping';
  discount_value: number;
  max_discount_amount?: number;
  minimum_order_amount: number;
  is_valid: boolean;
}
