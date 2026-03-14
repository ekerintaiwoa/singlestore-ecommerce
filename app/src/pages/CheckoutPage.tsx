import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useCart } from '@/hooks/useCart';
import { orderAPI, addressAPI } from '@/services/api';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { RadioGroup, RadioGroupItem } from '@/components/ui/radio-group';
import { Label } from '@/components/ui/label';
import { Badge } from '@/components/ui/badge';
import { Separator } from '@/components/ui/separator';
import { useToast } from '@/hooks/use-toast';
import {
  CreditCard,
  Wallet,
  Truck,
  MapPin,
  Check,
  ChevronRight,
  Lock,
  Package,
  ShoppingCart,
  Minus,
  Plus,
  Trash2,
  Home
} from 'lucide-react';

interface Address {
  id: number;
  label: string;
  full_name: string;
  phone: string;
  address_line_1: string;
  city: string;
  state: string;
  postal_code: string;
  is_default?: boolean;
}

export default function CheckoutPage() {
  const { cart, refreshCart, updateQuantity, removeItem, isLoading: cartLoading, isInitializing } = useCart();
  const navigate = useNavigate();
  const { toast } = useToast();
  const [addresses, setAddresses] = useState<Address[]>([]);
  const [selectedAddress, setSelectedAddress] = useState<number | null>(null);
  const [paymentMethod, setPaymentMethod] = useState('card');
  const [isProcessing, setIsProcessing] = useState(false);
  const [fulfillmentType, setFulfillmentType] = useState<'shipping' | 'pickup'>('shipping');
  const [pickupVendorId, setPickupVendorId] = useState<number | null>(null);
  const [step] = useState(1);

  useEffect(() => {
    fetchAddresses();
  }, []);

  const fetchAddresses = async () => {
    try {
      const response = await addressAPI.getAddresses();
      const addrs = response.data.results || response.data || [];
      setAddresses(addrs);
      const defaultAddr = addrs.find((a: Address) => a.is_default);
      if (defaultAddr) {
        setSelectedAddress(defaultAddr.id);
      } else if (addrs.length > 0) {
        setSelectedAddress(addrs[0].id);
      }
    } catch (error) {
      console.error('Error fetching addresses:', error);
    }
  };

  const handlePlaceOrder = async () => {
    if (fulfillmentType === 'shipping' && !selectedAddress) {
      toast({
        title: 'Select Address',
        description: 'Please select a shipping address',
        variant: 'destructive',
      });
      return;
    }

    if (fulfillmentType === 'pickup' && !pickupVendorId) {
      toast({
        title: 'Select Pickup Store',
        description: 'Please select a store for pickup',
        variant: 'destructive',
      });
      return;
    }

    try {
      setIsProcessing(true);
      const orderData: any = {
        payment_method: paymentMethod,
      };

      if (fulfillmentType === 'shipping') {
        orderData.shipping_address_id = selectedAddress;
        orderData.billing_address_id = selectedAddress;
        orderData.fulfillment_type = 'shipping';
      } else {
        orderData.fulfillment_type = 'pickup';
        orderData.pickup_store_id = pickupVendorId;
        // billing address optional for pickup
        if (selectedAddress) orderData.billing_address_id = selectedAddress;
      }

      const response = await orderAPI.createOrder(orderData);
      const order = response.data;

      toast({
        title: 'Order Placed!',
        description: `Your order #${order.order_number} has been placed successfully.`,
      });

      refreshCart();
      navigate(`/order-success/${order.order_number}`);
    } catch (error: any) {
      toast({
        title: 'Error',
        description: error.response?.data?.error || 'Failed to place order',
        variant: 'destructive',
      });
    } finally {
      setIsProcessing(false);
    }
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

  if (!cart || cart.items.length === 0) {
    return (
      <div className="min-h-screen bg-gray-50 py-16 text-center">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <Package className="h-24 w-24 text-gray-300 mx-auto mb-6" />
          <h1 className="text-2xl font-bold text-gray-900 mb-4">Your cart is empty</h1>
          <p className="text-gray-600 mb-8">Add some items to your cart before checking out.</p>
          <Button onClick={() => navigate('/products')} className="bg-blue-600 hover:bg-blue-700">
            Continue Shopping
          </Button>
        </div>
      </div>
    );
  }

  const selectedAddr = addresses.find(a => a.id === selectedAddress);

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="flex items-center gap-2 text-sm text-gray-600 mb-6">
          <span>Home</span>
          <ChevronRight className="h-4 w-4" />
          <span>Cart</span>
          <ChevronRight className="h-4 w-4" />
          <span className="text-gray-900 font-medium">Checkout</span>
        </div>

        <h1 className="text-2xl md:text-3xl font-bold text-gray-900 mb-8">Checkout</h1>

        {/* Progress Steps */}
        <div className="flex items-center justify-center mb-8">
          <div className="flex items-center">
            <div className={`w-10 h-10 rounded-full flex items-center justify-center ${step >= 1 ? 'bg-blue-600 text-white' : 'bg-gray-200'}`}>
              <MapPin className="h-5 w-5" />
            </div>
            <div className={`w-20 h-1 ${step >= 2 ? 'bg-blue-600' : 'bg-gray-200'}`} />
            <div className={`w-10 h-10 rounded-full flex items-center justify-center ${step >= 2 ? 'bg-blue-600 text-white' : 'bg-gray-200'}`}>
              <CreditCard className="h-5 w-5" />
            </div>
            <div className={`w-20 h-1 ${step >= 3 ? 'bg-blue-600' : 'bg-gray-200'}`} />
            <div className={`w-10 h-10 rounded-full flex items-center justify-center ${step >= 3 ? 'bg-blue-600 text-white' : 'bg-gray-200'}`}>
              <Check className="h-5 w-5" />
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-6">
            {/* Cart items summary */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <ShoppingCart className="h-5 w-5" />
                  Your Items
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                {cart?.items.map((item) => (
                  <div key={item.id} className="flex items-center gap-4">
                    <div className="w-16 h-16 bg-gray-100 rounded overflow-hidden flex-shrink-0">
                      {item.product_image ? (
                        <img
                          src={item.product_image}
                          alt={item.product_name}
                          className="w-full h-full object-cover"
                        />
                      ) : (
                        <div className="w-full h-full flex items-center justify-center">
                          <ShoppingCart className="h-8 w-8 text-gray-400" />
                        </div>
                      )}
                    </div>
                    <div className="flex-1 min-w-0">
                      <p className="font-medium text-gray-900 line-clamp-2">
                        {item.product_name}
                      </p>
                      <p className="text-sm text-gray-500">
                        €{Number(item.unit_price ?? 0).toFixed(2)} each
                      </p>
                    </div>
                    <div className="flex items-center gap-1">
                      <button
                        onClick={() => updateQuantity(item.id, item.quantity - 1)}
                        disabled={cartLoading || item.quantity <= 1}
                        className="p-1 hover:bg-gray-100 disabled:opacity-50 rounded"
                      >
                        <Minus className="h-4 w-4" />
                      </button>
                      <span className="w-6 text-center">{item.quantity}</span>
                      <button
                        onClick={() => updateQuantity(item.id, item.quantity + 1)}
                        disabled={cartLoading}
                        className="p-1 hover:bg-gray-100 disabled:opacity-50 rounded"
                      >
                        <Plus className="h-4 w-4" />
                      </button>
                    </div>
                    <button
                      onClick={() => removeItem(item.id)}
                      disabled={cartLoading}
                      className="p-1 text-red-500 hover:bg-red-50 rounded"
                      title="Remove"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                ))}
              </CardContent>
            </Card>

            {/* Shipping Address */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Home className="h-5 w-5" />
                  Shipping Address
                </CardTitle>
              </CardHeader>
              <CardContent>
                {addresses.length === 0 ? (
                  <div className="text-center py-8">
                    <p className="text-gray-500 mb-4">No addresses saved</p>
                    <Button onClick={() => navigate('/addresses')} variant="outline">
                      Add Address
                    </Button>
                  </div>
                ) : (
                  <RadioGroup
                    value={selectedAddress?.toString()}
                    onValueChange={(value) => setSelectedAddress(Number(value))}
                    className="space-y-4"
                  >
                    {addresses.map((address) => (
                      <div
                        key={address.id}
                        className={`flex items-start gap-3 p-4 border rounded-lg cursor-pointer transition ${
                          selectedAddress === address.id
                            ? 'border-blue-500 bg-blue-50'
                            : 'hover:bg-gray-50'
                        }`}
                        onClick={() => setSelectedAddress(address.id)}
                      >
                        <RadioGroupItem value={address.id.toString()} id={`addr-€{address.id}`} />
                        <div className="flex-1">
                          <div className="flex items-center gap-2">
                            <Label htmlFor={`addr-€{address.id}`} className="font-medium cursor-pointer">
                              {address.label}
                            </Label>
                            {address.is_default && (
                              <Badge variant="secondary" className="text-xs">Default</Badge>
                            )}
                          </div>
                          <p className="text-sm text-gray-600 mt-1">
                            {address.full_name}, {address.address_line_1}
                          </p>
                          <p className="text-sm text-gray-600">
                            {address.city}, {address.state} {address.postal_code}
                          </p>
                          <p className="text-sm text-gray-600">{address.phone}</p>
                        </div>
                      </div>
                    ))}
                  </RadioGroup>
                )}
              </CardContent>
            </Card>

            {/* Fulfillment Method (Shipping or Pickup) */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Truck className="h-5 w-5" />
                  Fulfillment
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  <div className={`flex items-center gap-3 p-4 border rounded-lg cursor-pointer transition ${fulfillmentType === 'shipping' ? 'border-blue-500 bg-blue-50' : 'hover:bg-gray-50'}`} onClick={() => setFulfillmentType('shipping')}>
                    <input type="radio" name="fulfillment" checked={fulfillmentType === 'shipping'} onChange={() => setFulfillmentType('shipping')} className="h-4 w-4" />
                    <div className="flex-1">
                      <Label htmlFor="fulfill-shipping" className="font-medium cursor-pointer">Ship to address</Label>
                      <p className="text-sm text-gray-500">Delivery to your selected shipping address</p>
                    </div>
                  </div>

                  <div className={`flex items-center gap-3 p-4 border rounded-lg cursor-pointer transition ${fulfillmentType === 'pickup' ? 'border-blue-500 bg-blue-50' : 'hover:bg-gray-50'}`} onClick={() => setFulfillmentType('pickup')}>
                    <input type="radio" name="fulfillment" checked={fulfillmentType === 'pickup'} onChange={() => setFulfillmentType('pickup')} className="h-4 w-4" />
                    <div className="flex-1">
                      <Label htmlFor="fulfill-pickup" className="font-medium cursor-pointer">Pickup at store</Label>
                      <p className="text-sm text-gray-500">Collect your order from a vendor store</p>
                    </div>
                  </div>

                  {fulfillmentType === 'pickup' && (
                    <div className="mt-3">
                      <Label className="text-sm font-medium">Select pickup store</Label>
                      <select
                        value={pickupVendorId ?? ''}
                        onChange={(e) => setPickupVendorId(e.target.value ? Number(e.target.value) : null)}
                        className="w-full mt-2 p-2 border rounded"
                      >
                        <option value="">-- Select Store --</option>
                        {Array.from(new Set(cart.items.map(i => JSON.stringify({ id: i.vendor, name: i.vendor_name })))).map((vstr) => {
                          const v = JSON.parse(vstr);
                          return (
                            <option key={v.id} value={v.id}>{v.name}</option>
                          );
                        })}
                      </select>
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>

            {/* Payment Method */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <CreditCard className="h-5 w-5" />
                  Payment Method
                </CardTitle>
              </CardHeader>
              <CardContent>
                <RadioGroup
                  value={paymentMethod}
                  onValueChange={setPaymentMethod}
                  className="space-y-4"
                >
                  <div
                    className={`flex items-center gap-3 p-4 border rounded-lg cursor-pointer transition ${
                      paymentMethod === 'card' ? 'border-blue-500 bg-blue-50' : 'hover:bg-gray-50'
                    }`}
                    onClick={() => setPaymentMethod('card')}
                  >
                    <RadioGroupItem value="card" id="payment-card" />
                    <CreditCard className="h-5 w-5 text-gray-600" />
                    <div className="flex-1">
                      <Label htmlFor="payment-card" className="font-medium cursor-pointer">
                        Credit/Debit Card
                      </Label>
                      <p className="text-sm text-gray-500">Pay securely with your card</p>
                    </div>
                    <div className="flex gap-1">
                      <Badge variant="outline">Visa</Badge>
                      <Badge variant="outline">MC</Badge>
                    </div>
                  </div>

                  <div
                    className={`flex items-center gap-3 p-4 border rounded-lg cursor-pointer transition ${
                      paymentMethod === 'wallet' ? 'border-blue-500 bg-blue-50' : 'hover:bg-gray-50'
                    }`}
                    onClick={() => setPaymentMethod('wallet')}
                  >
                    <RadioGroupItem value="wallet" id="payment-wallet" />
                    <Wallet className="h-5 w-5 text-gray-600" />
                    <div className="flex-1">
                      <Label htmlFor="payment-wallet" className="font-medium cursor-pointer">
                        MarketPlace Wallet
                      </Label>
                      <p className="text-sm text-gray-500">Pay using your wallet balance</p>
                    </div>
                  </div>

                  <div
                    className={`flex items-center gap-3 p-4 border rounded-lg cursor-pointer transition ${
                      paymentMethod === 'cod' ? 'border-blue-500 bg-blue-50' : 'hover:bg-gray-50'
                    }`}
                    onClick={() => setPaymentMethod('cod')}
                  >
                    <RadioGroupItem value="cod" id="payment-cod" />
                    <Truck className="h-5 w-5 text-gray-600" />
                    <div className="flex-1">
                      <Label htmlFor="payment-cod" className="font-medium cursor-pointer">
                        Cash on Delivery
                      </Label>
                      <p className="text-sm text-gray-500">Pay when you receive your order</p>
                    </div>
                  </div>
                </RadioGroup>
              </CardContent>
            </Card>

            {/* Order Items */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Package className="h-5 w-5" />
                  Order Items ({cart.item_count})
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {cart.items.map((item) => (
                    <div key={item.id} className="flex gap-4 py-4 border-b last:border-0">
                      <div className="w-20 h-20 bg-gray-100 rounded-lg overflow-hidden flex-shrink-0">
                        {item.product_image ? (
                          <img src={item.product_image} alt="" className="w-full h-full object-cover" />
                        ) : (
                          <div className="w-full h-full flex items-center justify-center">
                            <Package className="h-8 w-8 text-gray-400" />
                          </div>
                        )}
                      </div>
                      <div className="flex-1">
                        <p className="font-medium">{item.product_name}</p>
                        {item.variant_name && (
                          <p className="text-sm text-gray-500">{item.variant_name}</p>
                        )}
                        <p className="text-sm text-gray-500">Qty: {item.quantity}</p>
                      </div>
                      <div className="text-right">
                        <p className="font-semibold">€{Number(item.subtotal).toFixed(2)}</p>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Order Summary */}
          <div className="lg:col-span-1">
            <div className="sticky top-24 space-y-4">
              <Card>
                <CardHeader>
                  <CardTitle>Order Summary</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between">
                      <span className="text-gray-600">Subtotal</span>
                      <span>€{Number(cart.subtotal).toFixed(2)}</span>
                    </div>
                    {cart.discount_amount > 0 && (
                      <div className="flex justify-between text-green-600">
                        <span>Discount</span>
                        <span>-€{Number(cart.discount_amount).toFixed(2)}</span>
                      </div>
                    )}
                    <div className="flex justify-between">
                      <span className="text-gray-600">Shipping</span>
                      <span className={Number(cart.shipping_amount) === 0 ? 'text-green-600' : ''}>
                        {Number(cart.shipping_amount) === 0 ? 'FREE' : `€${Number(cart.shipping_amount).toFixed(2)}`}
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Tax</span>
                      <span>€{Number(cart.tax_amount).toFixed(2)}</span>
                    </div>
                  </div>

                  <Separator />

                  <div className="flex justify-between items-center">
                    <span className="font-semibold text-lg">Total</span>
                    <div className="text-right">
                      <span className="font-bold text-2xl text-gray-900">€{Number(cart.total).toFixed(2)}</span>
                      <p className="text-xs text-gray-500">Including VAT</p>
                    </div>
                  </div>

                  <Button
                    className="w-full bg-amber-400 hover:bg-amber-500 text-gray-900 font-semibold"
                    size="lg"
                    onClick={handlePlaceOrder}
                    disabled={isProcessing || (fulfillmentType === 'shipping' ? !selectedAddress : !pickupVendorId)}
                  >
                    {isProcessing ? 'Processing...' : 'Place Order'}
                  </Button>

                  <div className="flex items-center justify-center gap-2 text-sm text-gray-500">
                    <Lock className="h-4 w-4" />
                    <span>Secure Checkout</span>
                  </div>
                </CardContent>
              </Card>

              {/* Shipping Info */}
              {selectedAddr && (
                <Card>
                  <CardContent className="p-4">
                    <h4 className="font-medium mb-2 flex items-center gap-2">
                      <Truck className="h-4 w-4" />
                      Shipping to
                    </h4>
                    <p className="text-sm text-gray-600">
                      {selectedAddr.full_name}<br />
                      {selectedAddr.address_line_1}<br />
                      {selectedAddr.city}, {selectedAddr.state} {selectedAddr.postal_code}
                    </p>
                  </CardContent>
                </Card>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
