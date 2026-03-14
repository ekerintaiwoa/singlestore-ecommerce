import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { productAPI } from '@/services/api';
import type { Product } from '@/types';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Skeleton } from '@/components/ui/skeleton';
import {
  ArrowRight,
  Star,
  ShoppingBag,
  Store,
  TrendingUp,
  Sparkles,
  Clock,
  Truck,
  Shield,
  ChevronLeft,
  ChevronRight,
  Heart,
  Zap,
  Percent,
  Gift
} from 'lucide-react';

// Hero carousel slides
const heroSlides = [
  {
    id: 1,
    title: 'Biggest Sale of the Year',
    subtitle: 'Up to 70% off on selected items',
    cta: 'Shop Now',
    link: '/products?featured=true',
    bg: 'bg-gradient-to-r from-purple-600 via-blue-600 to-cyan-500',
    image: '🛍️'
  },
  {
    id: 2,
    title: 'New Year, New You',
    subtitle: 'Discover the latest fashion trends',
    cta: 'Explore Fashion',
    link: '/category/fashion',
    bg: 'bg-gradient-to-r from-pink-500 via-rose-500 to-orange-400',
    image: '👗'
  },
  {
    id: 3,
    title: 'Tech Deals You Can\'t Miss',
    subtitle: 'Save big on electronics & gadgets',
    cta: 'Shop Electronics',
    link: '/category/electronics',
    bg: 'bg-gradient-to-r from-emerald-500 via-teal-500 to-cyan-500',
    image: '💻'
  }
];

// Category icons
const categoryIcons: Record<string, string> = {
  electronics: '💻',
  fashion: '👕',
  'home-garden': '🏠',
  sports: '⚽',
  books: '📚',
  'health-beauty': '💄',
  toys: '🧸',
  automotive: '🚗',
};

export default function HomePage() {
  const [featuredProducts, setFeaturedProducts] = useState<Product[]>([]);
  const [bestsellers, setBestsellers] = useState<Product[]>([]);
  const [newArrivals, setNewArrivals] = useState<Product[]>([]);
  const [categories, setCategories] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [currentSlide, setCurrentSlide] = useState(0);
  const [flashDeals, setFlashDeals] = useState<Product[]>([]);
  const [timeLeft, setTimeLeft] = useState({ hours: 23, minutes: 59, seconds: 59 });

  // Auto-advance carousel
  useEffect(() => {
    const timer = setInterval(() => {
      setCurrentSlide((prev) => (prev + 1) % heroSlides.length);
    }, 5000);
    return () => clearInterval(timer);
  }, []);

  // Countdown timer
  useEffect(() => {
    const timer = setInterval(() => {
      setTimeLeft((prev) => {
        if (prev.seconds > 0) return { ...prev, seconds: prev.seconds - 1 };
        if (prev.minutes > 0) return { ...prev, minutes: prev.minutes - 1, seconds: 59 };
        if (prev.hours > 0) return { hours: prev.hours - 1, minutes: 59, seconds: 59 };
        return { hours: 23, minutes: 59, seconds: 59 };
      });
    }, 1000);
    return () => clearInterval(timer);
  }, []);

  useEffect(() => {
    fetchHomeData();
  }, []);

  const fetchHomeData = async () => {
    try {
      setIsLoading(true);

      // Fetch all data in parallel
      const [
        featuredRes,
        bestsellersRes,
        newArrivalsRes,
        categoriesRes,
        flashDealsRes
      ] = await Promise.all([
        productAPI.getFeaturedProducts(),
        productAPI.getBestsellers(),
        productAPI.getNewArrivals(),
        productAPI.getCategories(),
        productAPI.getProducts({ is_on_sale: true })
      ]);

      setCategories(categoriesRes.data.results || categoriesRes.data || []);
      setFlashDeals(flashDealsRes.data.results?.slice(0, 4) || []);
    } catch (error) {
      console.error('Error fetching home data:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const nextSlide = () => setCurrentSlide((prev) => (prev + 1) % heroSlides.length);
  const prevSlide = () => setCurrentSlide((prev) => (prev - 1 + heroSlides.length) % heroSlides.length);

  return (
    <div className="min-h-screen bg-gray-100">
      {/* Hero Carousel */}
      <section className="relative h-[400px] md:h-[500px] overflow-hidden">
        {heroSlides.map((slide, index) => (
          <div
            key={slide.id}
            className={`absolute inset-0 transition-opacity duration-700 ${index === currentSlide ? 'opacity-100' : 'opacity-0'
              }`}
          >
            <div className={`h-full ${slide.bg} flex items-center`}>
              <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 w-full">
                <div className="grid md:grid-cols-2 gap-8 items-center">
                  <div className="text-white">
                    <Badge className="mb-4 bg-white/20 text-white border-0">
                      <Sparkles className="h-3 w-3 mr-1" />
                      Featured
                    </Badge>
                    <h1 className="text-4xl md:text-6xl font-bold mb-4">{slide.title}</h1>
                    <p className="text-xl md:text-2xl mb-8 text-white/90">{slide.subtitle}</p>
                    <Link to={slide.link}>
                      <Button size="lg" className="bg-white text-gray-900 hover:bg-gray-100">
                        {slide.cta}
                        <ArrowRight className="ml-2 h-5 w-5" />
                      </Button>
                    </Link>
                  </div>
                  <div className="hidden md:flex justify-center">
                    <span className="text-[200px] leading-none">{slide.image}</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        ))}

        {/* Carousel Controls */}
        <button
          onClick={prevSlide}
          className="absolute left-4 top-1/2 -translate-y-1/2 w-12 h-12 bg-white/20 hover:bg-white/30 rounded-full flex items-center justify-center text-white transition"
        >
          <ChevronLeft className="h-6 w-6" />
        </button>
        <button
          onClick={nextSlide}
          className="absolute right-4 top-1/2 -translate-y-1/2 w-12 h-12 bg-white/20 hover:bg-white/30 rounded-full flex items-center justify-center text-white transition"
        >
          <ChevronRight className="h-6 w-6" />
        </button>

        {/* Dots */}
        <div className="absolute bottom-4 left-1/2 -translate-x-1/2 flex gap-2">
          {heroSlides.map((_, index) => (
            <button
              key={index}
              onClick={() => setCurrentSlide(index)}
              className={`w-3 h-3 rounded-full transition ${index === currentSlide ? 'bg-white' : 'bg-white/50'
                }`}
            />
          ))}
        </div>
      </section>

      {/* Features Bar */}
      <section className="bg-white border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center">
                <Truck className="h-6 w-6 text-blue-600" />
              </div>
              <div>
                <p className="font-medium text-sm">Free Shipping</p>
                <p className="text-xs text-gray-500">On orders over €50</p>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 bg-green-100 rounded-full flex items-center justify-center">
                <Shield className="h-6 w-6 text-green-600" />
              </div>
              <div>
                <p className="font-medium text-sm">Secure Payment</p>
                <p className="text-xs text-gray-500">100% secure checkout</p>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 bg-purple-100 rounded-full flex items-center justify-center">
                <Zap className="h-6 w-6 text-purple-600" />
              </div>
              <div>
                <p className="font-medium text-sm">Fast Delivery</p>
                <p className="text-xs text-gray-500">2-3 business days</p>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <div className="w-12 h-12 bg-amber-100 rounded-full flex items-center justify-center">
                <Gift className="h-6 w-6 text-amber-600" />
              </div>
              <div>
                <p className="font-medium text-sm">Gift Cards</p>
                <p className="text-xs text-gray-500">Perfect for any occasion</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Flash Deals */}
      {flashDeals.length > 0 && (
        <section className="py-12">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="bg-gradient-to-r from-red-500 to-pink-500 rounded-2xl p-6 md:p-8">
              <div className="flex flex-col md:flex-row items-center justify-between mb-6">
                <div className="flex items-center gap-4 mb-4 md:mb-0">
                  <div className="w-14 h-14 bg-white rounded-full flex items-center justify-center">
                    <Zap className="h-7 w-7 text-red-500" />
                  </div>
                  <div className="text-white">
                    <h2 className="text-2xl md:text-3xl font-bold">Flash Deals</h2>
                    <p className="text-white/80">Limited time offers - Grab them now!</p>
                  </div>
                </div>
                <div className="flex items-center gap-2 text-white">
                  <Clock className="h-5 w-5" />
                  <span className="text-lg font-mono">
                    {String(timeLeft.hours).padStart(2, '0')}:
                    {String(timeLeft.minutes).padStart(2, '0')}:
                    {String(timeLeft.seconds).padStart(2, '0')}
                  </span>
                </div>
              </div>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                {flashDeals.map((product) => (
                  <FlashDealCard key={product.id} product={product} />
                ))}
              </div>
            </div>
          </div>
        </section>
      )}

      {/* Browse by Category */}
      <section className="py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-2xl font-bold text-gray-900">Browse by Category</h2>
            <Link to="/products">
              <Button variant="ghost" className="text-blue-600">
                View All
                <ArrowRight className="ml-2 h-4 w-4" />
              </Button>
            </Link>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-8 gap-4">
            {isLoading
              ? Array(8).fill(0).map((_, i) => (
                <Skeleton key={i} className="h-32 rounded-xl" />
              ))
              : categories.slice(0, 8).map((cat) => (
                <Link
                  key={cat.slug}
                  to={`/category/${cat.slug}`}
                  className="group bg-white rounded-xl p-4 text-center hover:shadow-lg transition-all duration-300 hover:-translate-y-1"
                >
                  <span className="text-4xl mb-2 block">{categoryIcons[cat.slug] || '📦'}</span>
                  <span className="text-sm font-medium text-gray-700 group-hover:text-blue-600">{cat.name}</span>
                </Link>
              ))}
          </div>
        </div>
      </section>

      {/* Featured Products */}
      <section className="py-12 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center gap-2">
              <Sparkles className="h-6 w-6 text-amber-500" />
              <h2 className="text-2xl font-bold text-gray-900">Featured Products</h2>
            </div>
            <Link to="/products?featured=true">
              <Button variant="ghost" className="text-blue-600">
                View All
                <ArrowRight className="ml-2 h-4 w-4" />
              </Button>
            </Link>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-5 gap-4">
            {isLoading
              ? Array(5).fill(0).map((_, i) => <ProductSkeleton key={i} />)
              : featuredProducts.slice(0, 10).map((product) => (
                <ProductCard key={product.id} product={product} />
              ))}
          </div>
        </div>
      </section>

      {/* Bestsellers */}
      <section className="py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center gap-2">
              <TrendingUp className="h-6 w-6 text-red-500" />
              <h2 className="text-2xl font-bold text-gray-900">Bestsellers</h2>
            </div>
            <Link to="/products?bestsellers=true">
              <Button variant="ghost" className="text-blue-600">
                View All
                <ArrowRight className="ml-2 h-4 w-4" />
              </Button>
            </Link>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-5 gap-4">
            {isLoading
              ? Array(5).fill(0).map((_, i) => <ProductSkeleton key={i} />)
              : bestsellers.slice(0, 10).map((product) => (
                <ProductCard key={product.id} product={product} />
              ))}
          </div>
        </div>
      </section>

      {/* New Arrivals */}
      <section className="py-12 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center gap-2">
              <Percent className="h-6 w-6 text-green-500" />
              <h2 className="text-2xl font-bold text-gray-900">New Arrivals</h2>
            </div>
            <Link to="/products?new=true">
              <Button variant="ghost" className="text-blue-600">
                View All
                <ArrowRight className="ml-2 h-4 w-4" />
              </Button>
            </Link>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-5 gap-4">
            {isLoading
              ? Array(5).fill(0).map((_, i) => <ProductSkeleton key={i} />)
              : newArrivals.slice(0, 10).map((product) => (
                <ProductCard key={product.id} product={product} />
              ))}
          </div>
        </div>
      </section>

    </div>
  );
}

// Product Card Component
function ProductCard({ product }: { product: Product }) {
  return (
    <Link to={`/products/${product.slug}`}>
      <Card className="group product-card h-full overflow-hidden border-0 shadow-sm hover:shadow-xl">
        <div className="relative aspect-square bg-gray-100 overflow-hidden">
          {product.featured_image ? (
            <img
              src={product.featured_image}
              alt={product.name}
              className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
            />
          ) : (
            <div className="w-full h-full flex items-center justify-center bg-gray-200">
              <ShoppingBag className="h-12 w-12 text-gray-400" />
            </div>
          )}
          {product.is_on_sale && (
            <Badge className="absolute top-2 left-2 bg-red-500 text-white">
              -{product.discount_percentage}%
            </Badge>
          )}
          {product.is_new && (
            <Badge className="absolute top-2 right-2 bg-green-500 text-white">
              New
            </Badge>
          )}
          <button className="absolute bottom-2 right-2 w-8 h-8 bg-white rounded-full flex items-center justify-center shadow-md opacity-0 group-hover:opacity-100 transition-opacity hover:bg-red-50">
            <Heart className="h-4 w-4 text-gray-600" />
          </button>
        </div>
        <CardContent className="p-3">
          <h3 className="font-medium text-gray-900 line-clamp-2 text-sm mb-2 min-h-[40px]">
            {product.name}
          </h3>
          <div className="flex items-center gap-1 mb-2">
            <div className="flex">
              {[...Array(5)].map((_, i) => (
                <Star
                  key={i}
                  className={`h-3 w-3 ${i < Math.floor(product.rating || 0)
                    ? 'fill-yellow-400 text-yellow-400'
                    : 'text-gray-300'
                    }`}
                />
              ))}
            </div>
            <span className="text-xs text-gray-500">({product.total_reviews || 0})</span>
          </div>
          <div className="flex items-center gap-2">
            <span className="font-bold text-lg text-gray-900">€{product.price}</span>
            {product.compare_at_price && (
              <span className="text-sm text-gray-500 line-through">
                €{product.compare_at_price}
              </span>
            )}
          </div>
        </CardContent>
      </Card>
    </Link>
  );
}

// Flash Deal Card
function FlashDealCard({ product }: { product: Product }) {
  const progress = Math.floor(Math.random() * 40) + 50; // Random progress 50-90%

  return (
    <Link to={`/products/${product.slug}`}>
      <Card className="bg-white overflow-hidden hover:shadow-lg transition-shadow">
        <div className="relative aspect-square bg-gray-100 overflow-hidden">
          {product.featured_image ? (
            <img
              src={product.featured_image}
              alt={product.name}
              className="w-full h-full object-cover"
            />
          ) : (
            <div className="w-full h-full flex items-center justify-center bg-gray-200">
              <ShoppingBag className="h-12 w-12 text-gray-400" />
            </div>
          )}
          <div className="absolute top-2 left-2 bg-red-500 text-white text-xs font-bold px-2 py-1 rounded">
            {product.discount_percentage}% OFF
          </div>
        </div>
        <CardContent className="p-3">
          <h3 className="font-medium text-gray-900 line-clamp-1 text-sm mb-2">
            {product.name}
          </h3>
          <div className="flex items-center gap-2 mb-2">
            <span className="font-bold text-red-500">€{product.price}</span>
            <span className="text-sm text-gray-400 line-through">
              €{product.compare_at_price}
            </span>
          </div>
          <div className="space-y-1">
            <div className="flex justify-between text-xs text-gray-500">
              <span>Sold: {progress}%</span>
              <span>{100 - progress} left</span>
            </div>
            <div className="h-2 bg-gray-200 rounded-full overflow-hidden">
              <div
                className="h-full bg-red-500 rounded-full transition-all"
                style={{ width: `${progress}%` }}
              />
            </div>
          </div>
        </CardContent>
      </Card>
    </Link>
  );
}


// Skeleton Components
function ProductSkeleton() {
  return (
    <Card className="overflow-hidden">
      <Skeleton className="aspect-square" />
      <CardContent className="p-3">
        <Skeleton className="h-3 w-20 mb-2" />
        <Skeleton className="h-4 w-full mb-2" />
        <Skeleton className="h-4 w-3/4 mb-3" />
        <Skeleton className="h-5 w-16" />
      </CardContent>
    </Card>
  );
}

