import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { orderAPI } from '@/services/api';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Separator } from '@/components/ui/separator';
import { Skeleton } from '@/components/ui/skeleton';
import {
  Package,
  Truck,
  CheckCircle,
  Clock,
  XCircle,
  MapPin,
  CreditCard,
  HelpCircle,
  MessageSquare,
  Printer
} from 'lucide-react';

interface Order {
  order_number: string;
  status: string;
  payment_status: string;
  total: string;
  subtotal: string;
  shipping_amount: string;
  tax_amount: string;
  discount_amount: string;
  created_at: string;
  items: Array<{
    id: number;
    product_name: string;
    product_slug: string;
    product_image: string | null;
    quantity: number;
    unit_price: string;
    subtotal: string;
  }>;
  shipping_address: {
    full_name: string;
    address_line_1: string;
    city: string;
    state: string;
    postal_code: string;
    phone: string;
  };
}

const statusConfig: Record<string, { label: string; color: string; icon: any; step: number }> = {
  pending: { label: 'Pending', color: 'bg-yellow-100 text-yellow-800', icon: Clock, step: 1 },
  processing: { label: 'Processing', color: 'bg-blue-100 text-blue-800', icon: Package, step: 2 },
  shipped: { label: 'Shipped', color: 'bg-purple-100 text-purple-800', icon: Truck, step: 3 },
  delivered: { label: 'Delivered', color: 'bg-green-100 text-green-800', icon: CheckCircle, step: 4 },
  cancelled: { label: 'Cancelled', color: 'bg-red-100 text-red-800', icon: XCircle, step: 0 },
};

export default function OrderDetailPage() {
  const { orderNumber } = useParams<{ orderNumber: string }>();
  const [order, setOrder] = useState<Order | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    if (orderNumber) {
      fetchOrder();
    }
  }, [orderNumber]);

  const fetchOrder = async () => {
    try {
      setIsLoading(true);
      const response = await orderAPI.getOrder(orderNumber!);
      setOrder(response.data);
    } catch (error) {
      console.error('Error fetching order:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 py-8">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
          <Skeleton className="h-8 w-48 mb-6" />
          <Skeleton className="h-96" />
        </div>
      </div>
    );
  }

  if (!order) {
    return (
      <div className="min-h-screen bg-gray-50 py-16 text-center">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
          <Package className="h-24 w-24 text-gray-300 mx-auto mb-6" />
          <h1 className="text-2xl font-bold text-gray-900 mb-4">Order not found</h1>
          <Link to="/orders">
            <Button>View My Orders</Button>
          </Link>
        </div>
      </div>
    );
  }

  const status = statusConfig[order.status] || statusConfig.pending;
  const StatusIcon = status.icon;
  const currentStep = status.step;

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Breadcrumb */}
        <div className="flex items-center gap-2 text-sm text-gray-600 mb-6">
          <Link to="/" className="hover:text-gray-900">Home</Link>
          <span>/</span>
          <Link to="/orders" className="hover:text-gray-900">My Orders</Link>
          <span>/</span>
          <span className="text-gray-900">#{order.order_number}</span>
        </div>

        {/* Header */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-6">
          <div>
            <h1 className="text-2xl font-bold text-gray-900">Order #{order.order_number}</h1>
            <p className="text-gray-500">Placed on {formatDate(order.created_at)}</p>
          </div>
          <div className="flex gap-3">
            <Button variant="outline" size="sm">
              <Printer className="h-4 w-4 mr-2" />
              Print
            </Button>
            <Badge className={status.color}>
              <StatusIcon className="h-3 w-3 mr-1" />
              {status.label}
            </Badge>
          </div>
        </div>

        {/* Progress Timeline */}
        {order.status !== 'cancelled' && (
          <Card className="mb-6">
            <CardContent className="p-6">
              <div className="flex items-center justify-between">
                {[
                  { icon: CheckCircle, label: 'Order Placed', step: 1 },
                  { icon: Package, label: 'Processing', step: 2 },
                  { icon: Truck, label: 'Shipped', step: 3 },
                  { icon: CheckCircle, label: 'Delivered', step: 4 },
                ].map((item, index) => {
                  const Icon = item.icon;
                  const isActive = currentStep >= item.step;
                  const isCurrent = currentStep === item.step;
                  
                  return (
                    <div key={index} className="flex flex-col items-center flex-1">
                      <div className={`w-10 h-10 rounded-full flex items-center justify-center ${
                        isActive ? 'bg-blue-600 text-white' : 'bg-gray-200 text-gray-400'
                      } ${isCurrent ? 'ring-4 ring-blue-100' : ''}`}>
                        <Icon className="h-5 w-5" />
                      </div>
                      <span className={`text-xs mt-2 ${isActive ? 'text-gray-900 font-medium' : 'text-gray-400'}`}>
                        {item.label}
                      </span>
                      {index < 3 && (
                        <div className={`absolute w-full h-1 top-5 left-1/2 -z-10 ${
                          currentStep > item.step ? 'bg-blue-600' : 'bg-gray-200'
                        }`} style={{ width: '25%', marginLeft: '5%' }} />
                      )}
                    </div>
                  );
                })}
              </div>
            </CardContent>
          </Card>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Order Items */}
          <div className="lg:col-span-2 space-y-6">
            <Card>
              <CardContent className="p-6">
                <h3 className="font-semibold mb-4">Order Items</h3>
                <div className="space-y-4">
                  {order.items.map((item) => (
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
                        <Link 
                          to={`/products/${item.product_slug}`}
                          className="font-medium hover:text-blue-600 transition"
                        >
                          {item.product_name}
                        </Link>
                        <p className="text-sm text-gray-500">Qty: {item.quantity}</p>
                        <p className="text-sm text-gray-500">€{parseFloat(item.unit_price).toFixed(2)} each</p>
                      </div>
                      <div className="text-right">
                        <p className="font-semibold">€{parseFloat(item.subtotal).toFixed(2)}</p>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            {/* Need Help */}
            <Card>
              <CardContent className="p-6">
                <h3 className="font-semibold mb-4 flex items-center gap-2">
                  <HelpCircle className="h-5 w-5" />
                  Need Help?
                </h3>
                <div className="flex gap-3">
                  <Button variant="outline" className="flex-1">
                    <MessageSquare className="h-4 w-4 mr-2" />
                    Contact Support
                  </Button>
                  <Button variant="outline" className="flex-1">
                    <Truck className="h-4 w-4 mr-2" />
                    Track Order
                  </Button>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Order Summary */}
          <div className="lg:col-span-1">
            <div className="space-y-6 sticky top-24">
              {/* Price Breakdown */}
              <Card>
                <CardContent className="p-6">
                  <h3 className="font-semibold mb-4">Order Summary</h3>
                  <div className="space-y-2 text-sm">
                    <div className="flex justify-between">
                      <span className="text-gray-600">Subtotal</span>
                      <span>€{parseFloat(order.subtotal).toFixed(2)}</span>
                    </div>
                    {parseFloat(order.discount_amount) > 0 && (
                      <div className="flex justify-between text-green-600">
                        <span>Discount</span>
                        <span>-€{parseFloat(order.discount_amount).toFixed(2)}</span>
                      </div>
                    )}
                    <div className="flex justify-between">
                      <span className="text-gray-600">Shipping</span>
                      <span>€{parseFloat(order.shipping_amount).toFixed(2)}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-600">Tax</span>
                      <span>€{parseFloat(order.tax_amount).toFixed(2)}</span>
                    </div>
                    <Separator />
                    <div className="flex justify-between items-center">
                      <span className="font-semibold text-lg">Total</span>
                      <span className="font-bold text-xl">€{parseFloat(order.total).toFixed(2)}</span>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Shipping Address */}
              <Card>
                <CardContent className="p-6">
                  <h3 className="font-semibold mb-4 flex items-center gap-2">
                    <MapPin className="h-5 w-5" />
                    Shipping Address
                  </h3>
                  <div className="text-sm">
                    <p className="font-medium">{order.shipping_address.full_name}</p>
                    <p className="text-gray-600">{order.shipping_address.address_line_1}</p>
                    <p className="text-gray-600">
                      {order.shipping_address.city}, {order.shipping_address.state} {order.shipping_address.postal_code}
                    </p>
                    <p className="text-gray-600 mt-2">{order.shipping_address.phone}</p>
                  </div>
                </CardContent>
              </Card>

              {/* Payment Info */}
              <Card>
                <CardContent className="p-6">
                  <h3 className="font-semibold mb-4 flex items-center gap-2">
                    <CreditCard className="h-5 w-5" />
                    Payment
                  </h3>
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-gray-600">Payment Status</span>
                    <Badge variant={order.payment_status === 'paid' ? 'default' : 'secondary'}>
                      {order.payment_status === 'paid' ? 'Paid' : 'Pending'}
                    </Badge>
                  </div>
                </CardContent>
              </Card>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
