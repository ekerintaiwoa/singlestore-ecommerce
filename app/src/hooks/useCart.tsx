import { createContext, useContext, useState, useEffect, type ReactNode } from 'react';
import type { Cart } from '@/types';
import { cartAPI } from '@/services/api';
import { useToast } from '@/hooks/use-toast';

interface CartContextType {
  cart: Cart | null;
  isLoading: boolean;
  isInitializing: boolean;
  addToCart: (productId: number, quantity?: number, variantId?: number) => Promise<void>;
  updateQuantity: (itemId: number, quantity: number) => Promise<void>;
  removeItem: (itemId: number) => Promise<void>;
  clearCart: () => Promise<void>;
  refreshCart: () => Promise<void>;
}

const CartContext = createContext<CartContextType | undefined>(undefined);

export function CartProvider({ children }: { children: ReactNode }) {
  const [cart, setCart] = useState<Cart | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isInitializing, setIsInitializing] = useState(true);
  const { toast } = useToast();

  useEffect(() => {
    fetchCart();
  }, []);

  const fetchCart = async () => {
    try {
      setIsInitializing(true);
      if (!localStorage.getItem('access_token')) {
        setCart({
          id: 0,
          items: [],
          item_count: 0,
          subtotal: 0,
          tax_amount: 0,
          shipping_amount: 0,
          discount_amount: 0,
          total: 0,
        } as Cart);
        return;
      }
      const response = await cartAPI.getCart();
      // Ensure cart data is properly formatted with numbers, not strings
      const cartData = response.data;
      if (cartData) {
        // Convert string values to numbers if needed
        const normalizedCart: Cart = {
          ...cartData,
          id: cartData.id || 0,
          subtotal: Number(cartData.subtotal || 0),
          tax_amount: Number(cartData.tax_amount || 0),
          shipping_amount: Number(cartData.shipping_amount || 0),
          discount_amount: Number(cartData.discount_amount || 0),
          total: Number(cartData.total || 0),
          item_count: cartData.item_count || 0,
          items: cartData.items || [],
        };
        setCart(normalizedCart);
      }
    } catch (error) {
      // If unauthorized, clear any invalid tokens and keep cart empty
      // so the app doesn't crash from failed cart fetches.
      // The API client will attempt token refresh via interceptor if possible.
      // Provide a gentle toast for visibility.
      console.error('Error fetching cart:', error);
      const status = (error as any)?.response?.status;
      if (status === 401) {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
      }
      // Set a default empty cart on error so pages can render
      setCart({
        id: 0,
        items: [],
        item_count: 0,
        subtotal: 0,
        tax_amount: 0,
        shipping_amount: 0,
        discount_amount: 0,
        total: 0,
      } as Cart);
    } finally {
      setIsInitializing(false);
    }
  };

  const addToCart = async (productId: number, quantity: number = 1, variantId?: number) => {
    setIsLoading(true);
    try {
      const response = await cartAPI.addToCart({
        product_id: productId,
        quantity,
        variant_id: variantId,
      });
      setCart(response.data);
      toast({
        title: 'Added to cart',
        description: 'Item has been added to your cart.',
      });
    } catch (error: any) {
      const status = error?.response?.status;
      if (status === 401) {
        localStorage.removeItem('access_token');
        localStorage.removeItem('refresh_token');
        window.location.href = `/login?next=${encodeURIComponent(window.location.pathname)}`;
        return;
      }
      toast({
        title: 'Error',
        description: error.response?.data?.error || 'Failed to add item to cart',
        variant: 'destructive',
      });
    } finally {
      setIsLoading(false);
    }
  };

  const updateQuantity = async (itemId: number, quantity: number) => {
    setIsLoading(true);
    try {
      const response = await cartAPI.updateCartItem(itemId, quantity);
      setCart(response.data);
    } catch (error: any) {
      toast({
        title: 'Error',
        description: error.response?.data?.error || 'Failed to update cart',
        variant: 'destructive',
      });
    } finally {
      setIsLoading(false);
    }
  };

  const removeItem = async (itemId: number) => {
    setIsLoading(true);
    try {
      const response = await cartAPI.removeFromCart(itemId);
      setCart(response.data);
      toast({
        title: 'Removed',
        description: 'Item has been removed from your cart.',
      });
    } catch (error: any) {
      toast({
        title: 'Error',
        description: error.response?.data?.error || 'Failed to remove item',
        variant: 'destructive',
      });
    } finally {
      setIsLoading(false);
    }
  };

  const clearCart = async () => {
    setIsLoading(true);
    try {
      const response = await cartAPI.clearCart();
      setCart(response.data);
    } catch (error) {
      console.error('Error clearing cart:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const refreshCart = async () => {
    await fetchCart();
  };

  return (
    <CartContext.Provider
      value={{
        cart,
        isLoading,
        isInitializing,
        addToCart,
        updateQuantity,
        removeItem,
        clearCart,
        refreshCart,
      }}
    >
      {children}
    </CartContext.Provider>
  );
}

export function useCart() {
  const context = useContext(CartContext);
  if (context === undefined) {
    throw new Error('useCart must be used within a CartProvider');
  }
  return context;
}
