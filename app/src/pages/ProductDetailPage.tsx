import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Link, useParams } from 'react-router-dom';
import { productAPI, wishlistAPI } from '@/services/api';
import { useCart } from '@/hooks/useCart';
import type { ProductDetail, Product } from '@/types';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Skeleton } from '@/components/ui/skeleton';
import { useToast } from '@/hooks/use-toast';
import { Separator } from '@/components/ui/separator';
import {
  Star,
  Heart,
  ShoppingCart,
  Minus,
  Plus,
  Store,
  Check,
  Truck,
  Shield,
  RotateCcw,
  Share2,
  Flag,
  ChevronRight,
  Zap
} from 'lucide-react';

export default function ProductDetailPage() {
  const { slug } = useParams<{ slug: string }>();
  const { toast } = useToast();
  const navigate = useNavigate();
  const [product, setProduct] = useState<ProductDetail | null>(null);
  const [relatedProducts, setRelatedProducts] = useState<Product[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [quantity, setQuantity] = useState(1);
  const [selectedVariant, setSelectedVariant] = useState<number | null>(null);
  const [selectedImage, setSelectedImage] = useState(0);
  const [isAddingToCart, setIsAddingToCart] = useState(false);

  useEffect(() => {
    if (slug) {
      fetchProduct();
    }
  }, [slug]);

  const fetchProduct = async () => {
    try {
      setIsLoading(true);
      const [productRes, relatedRes] = await Promise.all([
        productAPI.getProduct(slug!),
        productAPI.getRelatedProducts(slug!)
      ]);

      setProduct(productRes.data);
      setRelatedProducts(relatedRes.data || []);
    } catch (error) {
      console.error('Error fetching product:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const toggleWishlist = async () => {
    if (!product) return;
    try {
      await wishlistAPI.addToWishlist(product.id);
      setProduct({ ...product, is_in_wishlist: !product.is_in_wishlist });
      toast({
        title: product.is_in_wishlist ? 'Removed from wishlist' : 'Added to wishlist',
      });
    } catch (error) {
      console.error('Error toggling wishlist:', error);
      const status = (error as any)?.response?.status;
      if (status === 401) {
        navigate(`/login?next=${encodeURIComponent(window.location.pathname)}`);
        return;
      }
      toast({ title: 'Error', description: 'Failed to update wishlist', variant: 'destructive' });
    }
  };

  const { addToCart: addToCartContext } = useCart();

  const addToCart = async () => {
    if (!product) return;
    try {
      setIsAddingToCart(true);
      await addToCartContext(product.id, quantity, selectedVariant || undefined);
      // context already shows a generic toast, we can supplement with product name if desired
      toast({
        title: 'Added to cart',
        description: `${product.name} has been added to your cart.`,
      });
    } catch (error: any) {
      const status = error?.response?.status;
      if (status === 401) {
        navigate(`/login?next=${encodeURIComponent(window.location.pathname)}`);
        return;
      }
      toast({
        title: 'Error',
        description: error.response?.data?.error || 'Failed to add to cart',
        variant: 'destructive',
      });
    } finally {
      setIsAddingToCart(false);
    }
  };

  const shareProduct = async () => {
    if (navigator.share) {
      try {
        await navigator.share({
          title: product?.name,
          text: product?.short_description,
          url: window.location.href,
        });
      } catch (error) {
        console.log('Share cancelled');
      }
    } else {
      navigator.clipboard.writeText(window.location.href);
      toast({ title: 'Link copied to clipboard' });
    }
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 py-8">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            <Skeleton className="aspect-square rounded-xl" />
            <div className="space-y-4">
              <Skeleton className="h-8 w-3/4" />
              <Skeleton className="h-6 w-1/2" />
              <Skeleton className="h-4 w-full" />
              <Skeleton className="h-4 w-2/3" />
              <Skeleton className="h-12 w-48" />
              <Skeleton className="h-24 w-full" />
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (!product) {
    return (
      <div className="min-h-screen bg-gray-50 py-16 text-center">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <ShoppingCart className="h-24 w-24 text-gray-300 mx-auto mb-6" />
          <h1 className="text-2xl font-bold text-gray-900 mb-4">Product not found</h1>
          <p className="text-gray-600 mb-8">The product you're looking for doesn't exist.</p>
          <Link to="/products">
            <Button size="lg">Browse Products</Button>
          </Link>
        </div>
      </div>
    );
  }

  const currentPriceRaw = selectedVariant
    ? product.variants.find((v) => v.id === selectedVariant)?.final_price
    : product.price;
  const currentPrice = Number(currentPriceRaw ?? product.price);

  const compareAt = Number(product.compare_at_price ?? 0);
  const savings = compareAt > 0 ? compareAt - currentPrice : 0;

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Breadcrumb */}
      <div className="bg-white border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-3">
          <div className="flex items-center gap-2 text-sm text-gray-600">
            <Link to="/" className="hover:text-gray-900">Home</Link>
            <ChevronRight className="h-4 w-4" />
            <Link to="/products" className="hover:text-gray-900">Products</Link>
            {product.category && (
              <>
                <ChevronRight className="h-4 w-4" />
                <Link to={`/category/${product.category.slug}`} className="hover:text-gray-900">
                  {product.category.name}
                </Link>
              </>
            )}
            <ChevronRight className="h-4 w-4" />
            <span className="text-gray-900 truncate max-w-xs">{product.name}</span>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
          {/* Left Column - Images */}
          <div className="lg:col-span-5">
            <div className="bg-white rounded-xl p-4 shadow-sm">
              <div className="aspect-square bg-gray-100 rounded-lg overflow-hidden mb-4 relative">
                {product.images.length > 0 || product.featured_image ? (
                  <img
                    src={product.images[selectedImage]?.image || product.featured_image}
                    alt={product.name}
                    className="w-full h-full object-cover"
                  />
                ) : (
                  <div className="w-full h-full flex items-center justify-center">
                    <ShoppingCart className="h-24 w-24 text-gray-300" />
                  </div>
                )}
                {product.is_on_sale && (
                  <Badge className="absolute top-4 left-4 bg-red-500 text-white text-lg px-3 py-1">
                    -{product.discount_percentage}%
                  </Badge>
                )}
              </div>

              {/* Thumbnail Gallery */}
              {(product.images.length > 1 || product.featured_image) && (
                <div className="flex gap-2 overflow-x-auto pb-2">
                  {product.featured_image && (
                    <button
                      onClick={() => setSelectedImage(-1)}
                      className={`w-20 h-20 rounded-lg overflow-hidden border-2 flex-shrink-0 ${selectedImage === -1 ? 'border-blue-500' : 'border-transparent'
                        }`}
                    >
                      <img src={product.featured_image} alt="" className="w-full h-full object-cover" />
                    </button>
                  )}
                  {product.images.map((image, index) => (
                    <button
                      key={image.id}
                      onClick={() => setSelectedImage(index)}
                      className={`w-20 h-20 rounded-lg overflow-hidden border-2 flex-shrink-0 ${selectedImage === index ? 'border-blue-500' : 'border-transparent'
                        }`}
                    >
                      <img src={image.image} alt="" className="w-full h-full object-cover" />
                    </button>
                  ))}
                </div>
              )}
            </div>

            {/* Share & Report */}
            <div className="flex items-center justify-center gap-4 mt-4">
              <button
                onClick={shareProduct}
                className="flex items-center gap-2 text-gray-600 hover:text-gray-900"
              >
                <Share2 className="h-4 w-4" />
                Share
              </button>
              <button className="flex items-center gap-2 text-gray-600 hover:text-gray-900">
                <Flag className="h-4 w-4" />
                Report
              </button>
            </div>
          </div>

          {/* Middle Column - Product Info */}
          <div className="lg:col-span-4">
            <div className="bg-white rounded-xl p-6 shadow-sm">

              {/* Title */}
              <h1 className="text-2xl md:text-3xl font-bold text-gray-900 mb-4">
                {product.name}
              </h1>

              {/* Rating */}
              <div className="flex items-center gap-4 mb-4">
                {Number(product.rating) > 0 && (
                  <div className="flex items-center gap-2">
                    <div className="flex items-center bg-green-600 text-white px-2 py-1 rounded">
                      <span className="font-medium">{Number(product.rating).toFixed(1)}</span>
                      <Star className="h-4 w-4 ml-1 fill-white" />
                    </div>
                    <span className="text-gray-500">{product.total_reviews} ratings</span>
                  </div>
                )}
                <Badge variant={product.stock_status === 'in_stock' ? 'default' : 'secondary'}>
                  {product.stock_status === 'in_stock' ? 'In Stock' : 'Out of Stock'}
                </Badge>
              </div>

              {/* Price */}
              <div className="mb-6">
                <div className="flex items-baseline gap-3">
                  <span className="text-4xl font-bold text-gray-900">€{currentPrice.toFixed(2)}</span>
                  {compareAt > 0 && (
                    <span className="text-xl text-gray-500 line-through">
                      €{compareAt.toFixed(2)}
                    </span>
                  )}
                </div>
                {savings > 0 && (
                  <p className="text-green-600 text-sm mt-1">
                    You save: ${savings.toFixed(2)} ({product.discount_percentage}% off)
                  </p>
                )}
              </div>

              <Separator className="my-4" />

              {/* Short Description */}
              <p className="text-gray-600 mb-6">{product.short_description || product.description}</p>

              {/* Variants */}
              {product.has_variants && (product.variants?.length || 0) > 0 && (
                <div className="mb-6">
                  <h3 className="font-medium mb-3">Select Variant</h3>
                  <div className="flex flex-wrap gap-2">
                    {product.variants.map((variant) => (
                      <button
                        key={variant.id}
                        onClick={() => setSelectedVariant(variant.id)}
                        className={`px-4 py-2 border-2 rounded-lg transition ${selectedVariant === variant.id
                            ? 'border-blue-500 bg-blue-50'
                            : 'border-gray-200 hover:border-gray-300'
                          }`}
                      >
                        {variant.variant_name}
                        {variant.price_adjustment && variant.price_adjustment > 0 && (
                          <span className="ml-2 text-green-600">+${variant.price_adjustment}</span>
                        )}
                      </button>
                    ))}
                  </div>
                </div>
              )}

              {/* Quantity */}
              <div className="flex items-center gap-4 mb-6">
                <span className="font-medium">Quantity:</span>
                <div className="flex items-center border rounded-lg">
                  <button
                    onClick={() => setQuantity(Math.max(1, quantity - 1))}
                    className="p-3 hover:bg-gray-100 transition"
                  >
                    <Minus className="h-4 w-4" />
                  </button>
                  <span className="w-12 text-center font-medium">{quantity}</span>
                  <button
                    onClick={() => setQuantity(quantity + 1)}
                    className="p-3 hover:bg-gray-100 transition"
                  >
                    <Plus className="h-4 w-4" />
                  </button>
                </div>
              </div>

              {/* Actions */}
              <div className="space-y-3">
                <Button
                  size="lg"
                  className="w-full bg-amber-400 hover:bg-amber-500 text-gray-900 font-semibold"
                  onClick={addToCart}
                  disabled={product.stock_status !== 'in_stock' || isAddingToCart}
                >
                  <ShoppingCart className="h-5 w-5 mr-2" />
                  {isAddingToCart ? 'Adding...' : 'Add to Cart'}
                </Button>
                <Button
                  size="lg"
                  variant="outline"
                  className={`w-full ${product.is_in_wishlist ? 'bg-red-50 border-red-200' : ''}`}
                  onClick={toggleWishlist}
                >
                  <Heart className={`h-5 w-5 mr-2 ${product.is_in_wishlist ? 'fill-red-500 text-red-500' : ''}`} />
                  {product.is_in_wishlist ? 'In Wishlist' : 'Add to Wishlist'}
                </Button>
              </div>
              <div className="flex gap-3 mt-3">
                <Link to="/products" className="flex-1">
                  <Button variant="ghost" className="w-full">Continue Shopping</Button>
                </Link>
                <Link to="/checkout" className="flex-1">
                  <Button className="w-full">Proceed to Checkout</Button>
                </Link>
              </div>

              {/* Trust Badges */}
              <div className="grid grid-cols-3 gap-4 mt-6 pt-6 border-t">
                <div className="text-center">
                  <Truck className="h-6 w-6 mx-auto mb-2 text-blue-600" />
                  <p className="text-xs text-gray-600">Free Delivery</p>
                </div>
                <div className="text-center">
                  <Shield className="h-6 w-6 mx-auto mb-2 text-green-600" />
                  <p className="text-xs text-gray-600">Secure Payment</p>
                </div>
                <div className="text-center">
                  <RotateCcw className="h-6 w-6 mx-auto mb-2 text-purple-600" />
                  <p className="text-xs text-gray-600">30-Day Returns</p>
                </div>
              </div>
            </div>
          </div>

          {/* Right Column - Delivery & Offers */}
          <div className="lg:col-span-3">
            <div className="space-y-4">
              {/* Delivery Info */}
              <Card>
                <CardContent className="p-4">
                  <h3 className="font-semibold mb-3 flex items-center gap-2">
                    <Truck className="h-5 w-5" />
                    Delivery Options
                  </h3>
                  <div className="space-y-3 text-sm">
                    <div className="flex items-center gap-2">
                      <Check className="h-4 w-4 text-green-500" />
                      <span>Free delivery on orders over €50</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <Check className="h-4 w-4 text-green-500" />
                      <span>Express delivery available</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <Check className="h-4 w-4 text-green-500" />
                      <span>Cash on delivery</span>
                    </div>
                  </div>
                </CardContent>
              </Card>

              {/* Offers */}
              <Card>
                <CardContent className="p-4">
                  <h3 className="font-semibold mb-3 flex items-center gap-2">
                    <Zap className="h-5 w-5 text-amber-500" />
                    Available Offers
                  </h3>
                  <div className="space-y-3 text-sm">
                    <div className="flex items-start gap-2">
                      <Badge className="bg-green-100 text-green-700 text-xs">Bank Offer</Badge>
                      <span>10% off on HDFC Bank Cards</span>
                    </div>
                    <div className="flex items-start gap-2">
                      <Badge className="bg-blue-100 text-blue-700 text-xs">Partner Offer</Badge>
                      <span>Buy 2 Get 1 Free on select items</span>
                    </div>
                    <div className="flex items-start gap-2">
                      <Badge className="bg-purple-100 text-purple-700 text-xs">Cashback</Badge>
                      <span>5% cashback with Wallet</span>
                    </div>
                  </div>
                </CardContent>
              </Card>

            </div>
          </div>
        </div>

        {/* Product Details Tabs */}
        <div className="mt-12">
          <Tabs defaultValue="description" className="bg-white rounded-xl shadow-sm">
            <TabsList className="w-full justify-start border-b rounded-none p-0 h-auto">
              <TabsTrigger value="description" className="px-6 py-4 rounded-none data-[state=active]:border-b-2 data-[state=active]:border-blue-500">
                Description
              </TabsTrigger>
              <TabsTrigger value="specifications" className="px-6 py-4 rounded-none data-[state=active]:border-b-2 data-[state=active]:border-blue-500">
                Specifications
              </TabsTrigger>
              <TabsTrigger value="reviews" className="px-6 py-4 rounded-none data-[state=active]:border-b-2 data-[state=active]:border-blue-500">
                Reviews ({product.total_reviews})
              </TabsTrigger>
            </TabsList>

            <div className="p-6">
              <TabsContent value="description">
                <div className="prose max-w-none">
                  <p className="text-gray-600 whitespace-pre-line leading-relaxed">
                    {product.description}
                  </p>
                </div>
              </TabsContent>

              <TabsContent value="specifications">
                {product.attributes.length > 0 ? (
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {product.attributes.map((attr) => (
                      <div key={attr.id} className="flex border-b pb-3">
                        <dt className="w-1/3 font-medium text-gray-600">{attr.name}</dt>
                        <dd className="w-2/3 text-gray-900">{attr.value}</dd>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="text-gray-600">No specifications available</p>
                )}
              </TabsContent>

              <TabsContent value="reviews">
                {product.reviews.length > 0 ? (
                  <div className="space-y-6">
                    {product.reviews.map((review) => (
                      <div key={review.id} className="border-b pb-6 last:border-0">
                        <div className="flex items-center gap-3 mb-3">
                          <div className="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center">
                            <span className="font-medium text-blue-600">
                              {review.user_name.charAt(0).toUpperCase()}
                            </span>
                          </div>
                          <div>
                            <p className="font-medium">{review.user_name}</p>
                            <div className="flex items-center gap-2">
                              <div className="flex">
                                {[...Array(5)].map((_, i) => (
                                  <Star
                                    key={i}
                                    className={`h-4 w-4 ${i < review.rating
                                        ? 'fill-yellow-400 text-yellow-400'
                                        : 'text-gray-300'
                                      }`}
                                  />
                                ))}
                              </div>
                              <span className="text-sm text-gray-500">
                                {new Date(review.created_at).toLocaleDateString()}
                              </span>
                            </div>
                          </div>
                        </div>
                        {review.is_verified_purchase && (
                          <Badge variant="secondary" className="mb-2">
                            <Check className="h-3 w-3 mr-1" />
                            Verified Purchase
                          </Badge>
                        )}
                        <p className="text-gray-700">{review.comment}</p>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="text-center py-12">
                    <Star className="h-16 w-16 text-gray-300 mx-auto mb-4" />
                    <h3 className="text-lg font-semibold text-gray-900 mb-2">No reviews yet</h3>
                    <p className="text-gray-500">Be the first to review this product</p>
                  </div>
                )}
              </TabsContent>
            </div>
          </Tabs>
        </div>

        {/* Related Products */}
        {relatedProducts.length > 0 && (
          <div className="mt-12">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-2xl font-bold text-gray-900">Related Products</h2>
              <Link to="/products">
                <Button variant="ghost" className="text-blue-600">
                  View All
                  <ChevronRight className="ml-2 h-4 w-4" />
                </Button>
              </Link>
            </div>
            <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-5 gap-4">
              {relatedProducts.slice(0, 5).map((product) => (
                <Link key={product.id} to={`/products/${product.slug}`}>
                  <Card className="group hover:shadow-lg transition-shadow overflow-hidden h-full">
                    <div className="aspect-square bg-gray-100 overflow-hidden">
                      {product.featured_image ? (
                        <img
                          src={product.featured_image}
                          alt={product.name}
                          className="w-full h-full object-cover group-hover:scale-105 transition-transform"
                        />
                      ) : (
                        <div className="w-full h-full flex items-center justify-center bg-gray-200">
                          <ShoppingCart className="h-12 w-12 text-gray-400" />
                        </div>
                      )}
                    </div>
                    <CardContent className="p-3">
                      <h3 className="font-medium text-gray-900 line-clamp-2 text-sm mb-2">
                        {product.name}
                      </h3>
                      <span className="font-bold text-lg">€{product.price}</span>
                    </CardContent>
                  </Card>
                </Link>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
