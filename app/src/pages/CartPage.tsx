import { Link, useNavigate } from 'react-router-dom';
import { useCart } from '@/hooks/useCart';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Separator } from '@/components/ui/separator';
import { Badge } from '@/components/ui/badge';
import { useToast } from '@/hooks/use-toast';
import { useState } from 'react';
import {
  Minus,
  Plus,
  Trash2,
  ShoppingBag,
  ArrowRight,
  Truck,
  Shield,
  Gift,
  Tag,
  ChevronLeft,
  Package,
  Heart
} from 'lucide-react';

export default function CartPage() {
  const { cart, updateQuantity, removeItem, isLoading, isInitializing } = useCart();
  const navigate = useNavigate();
  const { toast } = useToast();
  const [couponCode, setCouponCode] = useState('');
  const [isApplyingCoupon, setIsApplyingCoupon] = useState(false);

  const handleApplyCoupon = async () => {
    if (!couponCode.trim()) return;
    setIsApplyingCoupon(true);
    // Simulate coupon application
    setTimeout(() => {
      toast({
        title: 'Invalid coupon',
        description: 'The coupon code you entered is not valid.',
        variant: 'destructive',
      });
      setIsApplyingCoupon(false);
    }, 1000);
  };

  const handleSaveForLater = (_itemId: number) => {
    toast({
      title: 'Saved for later',
      description: 'Item has been moved to your saved items.',
    });
  };

  // Show loading state while initializing
  if (isInitializing) {
    return (
      <div className="min-h-screen bg-gray-50 py-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <div className="inline-block">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
            <p className="mt-4 text-gray-600">Loading your cart...</p>
          </div>
        </div>
      </div>
    );
  }

  if (!cart || (Array.isArray(cart.items) && cart.items.length === 0)) {
      return (
        <div className="min-h-screen bg-gray-50 py-16">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="text-center max-w-md mx-auto">
              <div className="w-32 h-32 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-6">
                <ShoppingBag className="h-16 w-16 text-gray-400" />
              </div>
              <h1 className="text-2xl font-bold text-gray-900 mb-3">Your cart is empty</h1>
              <p className="text-gray-600 mb-8">
                Looks like you haven't added anything to your cart yet. Explore our products and find something you love!
              </p>
              <div className="flex flex-col sm:flex-row gap-4 justify-center">
                <Link to="/products">
                  <Button size="lg" className="bg-amber-400 hover:bg-amber-500 text-gray-900">
                    Start Shopping
                    <ArrowRight className="ml-2 h-5 w-5" />
                  </Button>
                </Link>
                <Link to="/products?featured=true">
                  <Button size="lg" variant="outline">
                    View Deals
                  </Button>
                </Link>
              </div>
            </div>
          </div>
        </div>
      );
    }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Breadcrumb */}
        <div className="flex items-center gap-2 text-sm text-gray-600 mb-6">
          <Link to="/" className="hover:text-gray-900">Home</Link>
          <span>/</span>
          <span className="text-gray-900">Shopping Cart</span>
        </div>

        <h1 className="text-2xl md:text-3xl font-bold text-gray-900 mb-6">
          Shopping Cart ({cart.item_count} items)
        </h1>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Cart Items */}
          <div className="lg:col-span-2 space-y-4">
            {/* Cart Header */}
            <div className="hidden md:flex items-center justify-between bg-white p-4 rounded-lg shadow-sm text-sm text-gray-500">
              <span className="flex-1">Product</span>
              <span className="w-32 text-center">Quantity</span>
              <span className="w-24 text-right">Total</span>
            </div>

            {/* Items */}
            <div className="space-y-4">
              {cart.items.map((item) => (
                <Card key={item.id} className="overflow-hidden">
                  <CardContent className="p-4">
                    <div className="flex flex-col md:flex-row gap-4">
                      {/* Product Image */}
                      <div className="w-full md:w-24 h-24 bg-gray-100 rounded-lg overflow-hidden flex-shrink-0">
                        {item.product_image ? (
                          <img
                            src={item.product_image}
                            alt={item.product_name}
                            className="w-full h-full object-cover"
                          />
                        ) : (
                          <div className="w-full h-full flex items-center justify-center">
                            <ShoppingBag className="h-8 w-8 text-gray-400" />
                          </div>
                        )}
                      </div>

                      {/* Product Info */}
                      <div className="flex-1 min-w-0">
                        <Link
                          to={`/products/${item.product_slug}`}
                          className="font-medium text-gray-900 hover:text-blue-600 line-clamp-2"
                        >
                          {item.product_name}
                        </Link>
                        {item.variant_name && (
                          <p className="text-sm text-gray-500 mt-1">{item.variant_name}</p>
                        )}
                        <p className="text-sm text-gray-500 mt-1">{item.vendor_name}</p>
                        <p className="text-sm font-medium text-gray-900 mt-2 md:hidden">
                          €{Number(item.unit_price ?? 0).toFixed(2)}
                        </p>
                      </div>

                      {/* Quantity Controls */}
                      <div className="flex items-center justify-between md:justify-center md:w-32">
                        <div className="flex items-center border rounded-lg">
                          <button
                            onClick={() => updateQuantity(item.id, item.quantity - 1)}
                            disabled={isLoading || item.quantity <= 1}
                            className="p-2 hover:bg-gray-100 disabled:opacity-50 transition"
                          >
                            <Minus className="h-4 w-4" />
                          </button>
                          <span className="w-10 text-center font-medium">{item.quantity}</span>
                          <button
                            onClick={() => updateQuantity(item.id, item.quantity + 1)}
                            disabled={isLoading}
                            className="p-2 hover:bg-gray-100 disabled:opacity-50 transition"
                          >
                            <Plus className="h-4 w-4" />
                          </button>
                        </div>
                      </div>

                      {/* Total & Actions */}
                      <div className="flex items-center justify-between md:justify-end md:w-24 gap-4">
                        <span className="font-semibold text-lg hidden md:block">
                          €{Number(item.subtotal ?? 0).toFixed(2)}
                        </span>
                        <div className="flex items-center gap-2">
                          <button
                            onClick={() => handleSaveForLater(item.id)}
                            className="p-2 text-gray-500 hover:text-blue-600 hover:bg-blue-50 rounded transition"
                            title="Save for later"
                          >
                            <Heart className="h-5 w-5" />
                          </button>
                          <button
                            onClick={() => removeItem(item.id)}
                            disabled={isLoading}
                            className="p-2 text-gray-500 hover:text-red-600 hover:bg-red-50 rounded transition"
                            title="Remove"
                          >
                            <Trash2 className="h-5 w-5" />
                          </button>
                        </div>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>

            {/* Continue Shopping */}
            <Link to="/products">
              <Button variant="ghost" className="text-blue-600">
                <ChevronLeft className="h-4 w-4 mr-2" />
                Continue Shopping
              </Button>
            </Link>
          </div>

          {/* Order Summary */}
          <div className="lg:col-span-1">
            <div className="space-y-4 sticky top-24">
              <Card>
                <CardHeader>
                  <CardTitle className="text-lg">Order Summary</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  {/* Coupon Code */}
                  <div className="space-y-2">
                    <Label className="text-sm font-medium flex items-center gap-2">
                      <Tag className="h-4 w-4" />
                      Apply Coupon Code
                    </Label>
                    <div className="flex gap-2">
                      <Input
                        type="text"
                        placeholder="Enter code"
                        value={couponCode}
                        onChange={(e) => setCouponCode(e.target.value)}
                        className="flex-1"
                      />
                      <Button
                        onClick={handleApplyCoupon}
                        disabled={!couponCode.trim() || isApplyingCoupon}
                        variant="outline"
                      >
                        Apply
                      </Button>
                    </div>
                  </div>

                  <Separator />

                  {/* Price Breakdown */}
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between">
                      <span className="text-gray-600">Subtotal ({cart.item_count} items)</span>
                      <span>€{Number(cart.subtotal ?? 0).toFixed(2)}</span>
                    </div>
                    {Number(cart.discount_amount ?? 0) > 0 && (
                      <div className="flex justify-between text-green-600">
                        <span>Discount</span>
                        <span>-€{Number(cart.discount_amount ?? 0).toFixed(2)}</span>
                      </div>
                    )}
                    <div className="flex justify-between">
                      <span className="text-gray-600">Shipping</span>
                      <span className={Number(cart.shipping_amount ?? 0) === 0 ? 'text-green-600' : ''}>
                        {Number(cart.shipping_amount ?? 0) === 0 ? 'FREE' : `€${Number(cart.shipping_amount ?? 0).toFixed(2)}`}
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Tax</span>
                      <span>€{Number(cart.tax_amount ?? 0).toFixed(2)}</span>
                    </div>
                  </div>

                  <Separator />

                  {/* Total */}
                  <div className="flex justify-between items-center">
                    <span className="font-semibold text-lg">Total</span>
                    <div className="text-right">
                      <span className="font-bold text-2xl text-gray-900">€{Number(cart.total ?? 0).toFixed(2)}</span>
                      <p className="text-xs text-gray-500">Including VAT</p>
                    </div>
                  </div>

                  {/* Checkout Button */}
                  <Button
                    className="w-full bg-amber-400 hover:bg-amber-500 text-gray-900 font-semibold"
                    size="lg"
                    onClick={() => navigate('/checkout')}
                  >
                    Proceed to Checkout
                    <ArrowRight className="ml-2 h-5 w-5" />
                  </Button>

                  {/* Secure Checkout */}
                  <div className="flex items-center justify-center gap-2 text-sm text-gray-500">
                    <Shield className="h-4 w-4" />
                    <span>Secure Checkout</span>
                  </div>
                </CardContent>
              </Card>

              {/* Benefits */}
              <Card>
                <CardContent className="p-4 space-y-3">
                  <div className="flex items-center gap-3 text-sm">
                    <Truck className="h-5 w-5 text-blue-600" />
                    <span>Free shipping on orders over €50</span>
                  </div>
                  <div className="flex items-center gap-3 text-sm">
                    <Package className="h-5 w-5 text-green-600" />
                    <span>30-day return policy</span>
                  </div>
                  <div className="flex items-center gap-3 text-sm">
                    <Gift className="h-5 w-5 text-purple-600" />
                    <span>Gift wrapping available</span>
                  </div>
                </CardContent>
              </Card>

              {/* Payment Methods */}
              <div className="bg-white rounded-lg p-4 shadow-sm">
                <p className="text-sm font-medium text-gray-600 mb-3">We accept:</p>
                <div className="flex gap-2 flex-wrap">
                  <Badge variant="outline" className="px-3 py-1">Visa</Badge>
                  <Badge variant="outline" className="px-3 py-1">Mastercard</Badge>
                  <Badge variant="outline" className="px-3 py-1">PayPal</Badge>
                  <Badge variant="outline" className="px-3 py-1">Apple Pay</Badge>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

// Label component for the coupon section
function Label({ children, className }: { children: React.ReactNode; className?: string }) {
  return (
    <label className={`block text-sm font-medium text-gray-700 mb-1 ${className}`}>
      {children}
    </label>
  );
}
