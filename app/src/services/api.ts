import axios, { type AxiosInstance, type AxiosError } from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api';


// Create axios instance //
const api: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor to handle token refresh
api.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && originalRequest) {
      const refreshToken = localStorage.getItem('refresh_token');

      if (refreshToken) {
        try {
          const response = await axios.post(`${API_BASE_URL}/token/refresh/`, {
            refresh: refreshToken,
          });

          const { access } = response.data;
          localStorage.setItem('access_token', access);

          originalRequest.headers.Authorization = `Bearer ${access}`;
          return api(originalRequest);
        } catch (refreshError) {
          // Refresh failed, logout user
          localStorage.removeItem('access_token');
          localStorage.removeItem('refresh_token');
          window.location.href = '/login';
          return Promise.reject(refreshError);
        }
      }
    }

    return Promise.reject(error);
  }
);

// Auth API
export const authAPI = {
  login: (email: string, password: string) =>
    api.post('/accounts/login/', { email, password }),

  register: (data: any) =>
    api.post('/accounts/register/', data),

  logout: (refreshToken: string) =>
    api.post('/accounts/logout/', { refresh_token: refreshToken }),

  getProfile: () =>
    api.get('/accounts/profile/'),

  updateProfile: (data: any) =>
    api.patch('/accounts/profile/update/', data),

  changePassword: (data: any) =>
    api.post('/accounts/change-password/', data),

  getDashboard: () =>
    api.get('/accounts/dashboard/'),
};

// Product API
export const productAPI = {
  getCategories: () =>
    api.get('/products/categories/'),

  getProducts: (params?: any) =>
    api.get('/products/', { params }),

  getProduct: (slug: string) =>
    api.get(`/products/${slug}/`),

  searchProducts: (query: string) =>
    api.get('/products/search/', { params: { q: query } }),

  getFeaturedProducts: () =>
    api.get('/products/featured/'),

  getBestsellers: (params?: any) =>
    api.get('/products/bestsellers/', { params }),

  getNewArrivals: () =>
    api.get('/products/new-arrivals/'),

  getRelatedProducts: (slug: string) =>
    api.get(`/products/${slug}/related/`),

  getProductReviews: (slug: string) =>
    api.get(`/products/${slug}/reviews/`),

  createProductReview: (slug: string, data: any) =>
    api.post(`/products/${slug}/reviews/create/`, data),
};

// Wishlist API
export const wishlistAPI = {
  getWishlist: () =>
    api.get('/products/wishlist/'),

  addToWishlist: (productId: number) =>
    api.post('/products/wishlist/add/', { product: productId }),

  removeFromWishlist: (productId: number) =>
    api.delete(`/products/wishlist/remove/${productId}/`),
};

// Cart API
export const cartAPI = {
  getCart: () =>
    api.get('/orders/cart/'),

  addToCart: (data: any) =>
    api.post('/orders/cart/add/', data),

  updateCartItem: (itemId: number, quantity: number) =>
    api.put(`/orders/cart/update/${itemId}/`, { quantity }),

  removeFromCart: (itemId: number) =>
    api.delete(`/orders/cart/remove/${itemId}/`),

  clearCart: () =>
    api.delete('/orders/cart/clear/'),
};

// Order API
export const orderAPI = {
  getOrders: () =>
    api.get('/orders/'),

  getOrder: (orderNumber: string) =>
    api.get(`/orders/${orderNumber}/`),

  createOrder: (data: any) =>
    api.post('/orders/create/', data),

  cancelOrder: (orderNumber: string) =>
    api.post(`/orders/${orderNumber}/cancel/`),

  getCheckoutSummary: () =>
    api.get('/orders/checkout/summary/'),

  validateCoupon: (code: string, cartTotal: number) =>
    api.post('/orders/coupons/validate/', { code, cart_total: cartTotal }),
};

// Payment API
export const paymentAPI = {
  createPaymentIntent: (orderNumber: string) =>
    api.post('/payments/create-intent/', { order_number: orderNumber }),

  confirmPayment: (paymentIntentId: string) =>
    api.post('/payments/confirm/', { payment_intent_id: paymentIntentId }),

  getWallet: () =>
    api.get('/payments/wallet/'),

  topUpWallet: (amount: number, paymentMethod: string) =>
    api.post('/payments/wallet/topup/', { amount, payment_method: paymentMethod }),

  payWithWallet: (orderNumber: string) =>
    api.post('/payments/wallet/pay/', { order_number: orderNumber }),
};

// Recommendation API
export const recommendationAPI = {
  getHomePageData: () =>
    api.get('/recommendations/homepage/'),

  getPersonalized: () =>
    api.get('/recommendations/personalized/'),

  getForYou: () =>
    api.get('/recommendations/for-you/'),

  getTrending: (period?: string) =>
    api.get('/recommendations/trending/', { params: { period } }),

  getSimilarProducts: (productId: number) =>
    api.get(`/recommendations/similar/${productId}/`),

  getFrequentlyBoughtTogether: (productId: number) =>
    api.get(`/recommendations/frequently-bought/${productId}/`),

  trackInteraction: (data: any) =>
    api.post('/recommendations/track/', data),
};

// Address API
export const addressAPI = {
  getAddresses: () =>
    api.get('/accounts/addresses/'),

  createAddress: (data: any) =>
    api.post('/accounts/addresses/', data),

  updateAddress: (id: number, data: any) =>
    api.patch(`/accounts/addresses/${id}/`, data),

  deleteAddress: (id: number) =>
    api.delete(`/accounts/addresses/${id}/`),
};

export default api;
