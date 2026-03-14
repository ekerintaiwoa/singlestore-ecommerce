import { useEffect, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { productAPI, vendorAPI } from '@/services/api';
import type { Product, Vendor } from '@/types';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Skeleton } from '@/components/ui/skeleton';
import { Tabs, TabsList, TabsTrigger } from '@/components/ui/tabs';
import {
  Search,
  ShoppingBag,
  Store,
  Star,
  X,
  ChevronRight
} from 'lucide-react';

export default function SearchPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const query = searchParams.get('q') || '';
  
  const [products, setProducts] = useState<Product[]>([]);
  const [vendors, setVendors] = useState<Vendor[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [searchQuery, setSearchQuery] = useState(query);
  const [activeTab, setActiveTab] = useState('all');

  useEffect(() => {
    if (query) {
      performSearch(query);
    }
  }, [query]);

  const performSearch = async (searchTerm: string) => {
    try {
      setIsLoading(true);
      const [productsRes, vendorsRes] = await Promise.all([
        productAPI.searchProducts(searchTerm),
        vendorAPI.searchVendors(searchTerm),
      ]);
      
      setProducts(productsRes.data.results || productsRes.data || []);
      setVendors(vendorsRes.data.results || vendorsRes.data || []);
    } catch (error) {
      console.error('Error searching:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      setSearchParams({ q: searchQuery });
      performSearch(searchQuery);
    }
  };

  const totalResults = products.length + vendors.length;

  const filteredResults = activeTab === 'products' 
    ? { products, vendors: [] }
    : activeTab === 'vendors'
    ? { products: [], vendors }
    : { products, vendors };

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Breadcrumb */}
        <div className="flex items-center gap-2 text-sm text-gray-600 mb-6">
          <Link to="/" className="hover:text-gray-900">Home</Link>
          <ChevronRight className="h-4 w-4" />
          <span className="text-gray-900">Search</span>
        </div>

        {/* Search Header */}
        <div className="mb-8">
          <h1 className="text-2xl md:text-3xl font-bold text-gray-900 mb-4">
            {query ? `Search Results for "${query}"` : 'Search'}
          </h1>
          
          <form onSubmit={handleSearch} className="flex gap-3 max-w-2xl">
            <div className="relative flex-1">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-5 w-5 text-gray-400" />
              <Input
                type="text"
                placeholder="Search products, vendors..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="pl-10"
              />
            </div>
            <Button type="submit" className="bg-blue-600 hover:bg-blue-700">
              Search
            </Button>
            {query && (
              <Button 
                type="button" 
                variant="outline"
                onClick={() => {
                  setSearchQuery('');
                  setSearchParams({});
                }}
              >
                <X className="h-4 w-4" />
              </Button>
            )}
          </form>
        </div>

        {isLoading ? (
          <div className="space-y-8">
            <Skeleton className="h-8 w-48" />
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              {Array(8).fill(0).map((_, i) => (
                <Skeleton key={i} className="h-64" />
              ))}
            </div>
          </div>
        ) : query ? (
          <>
            {/* Results Summary */}
            <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-6">
              <p className="text-gray-600">
                Found <span className="font-semibold text-gray-900">{totalResults}</span> results
                {products.length > 0 && (
                  <span> ({products.length} products</span>
                )}
                {vendors.length > 0 && (
                  <span>{products.length > 0 ? ', ' : ' ('}{vendors.length} vendors)</span>
                )}
                {totalResults > 0 && <span>)</span>}
              </p>
              
              <Tabs value={activeTab} onValueChange={setActiveTab}>
                <TabsList>
                  <TabsTrigger value="all">All</TabsTrigger>
                  {products.length > 0 && <TabsTrigger value="products">Products</TabsTrigger>}
                  {vendors.length > 0 && <TabsTrigger value="vendors">Vendors</TabsTrigger>}
                </TabsList>
              </Tabs>
            </div>

            {totalResults === 0 ? (
              <div className="text-center py-16">
                <Search className="h-24 w-24 text-gray-300 mx-auto mb-6" />
                <h2 className="text-xl font-semibold text-gray-900 mb-2">No results found</h2>
                <p className="text-gray-600 mb-6">
                  We couldn't find anything matching "{query}". Try different keywords.
                </p>
                <div className="flex gap-3 justify-center">
                  <Link to="/products">
                    <Button variant="outline">Browse Products</Button>
                  </Link>
                  <Link to="/vendors">
                    <Button variant="outline">Browse Vendors</Button>
                  </Link>
                </div>
              </div>
            ) : (
              <div className="space-y-8">
                {/* Products Section */}
                {(activeTab === 'all' || activeTab === 'products') && filteredResults.products.length > 0 && (
                  <div>
                    <div className="flex items-center justify-between mb-4">
                      <h2 className="text-xl font-bold text-gray-900">Products</h2>
                      {activeTab === 'all' && products.length > 4 && (
                        <button 
                          onClick={() => setActiveTab('products')}
                          className="text-blue-600 hover:underline text-sm"
                        >
                          View all {products.length}
                        </button>
                      )}
                    </div>
                    <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-5 gap-4">
                      {(activeTab === 'all' ? products.slice(0, 5) : products).map((product) => (
                        <ProductCard key={product.id} product={product} />
                      ))}
                    </div>
                  </div>
                )}

                {/* Vendors Section */}
                {(activeTab === 'all' || activeTab === 'vendors') && filteredResults.vendors.length > 0 && (
                  <div>
                    <div className="flex items-center justify-between mb-4">
                      <h2 className="text-xl font-bold text-gray-900">Vendors</h2>
                      {activeTab === 'all' && vendors.length > 3 && (
                        <button 
                          onClick={() => setActiveTab('vendors')}
                          className="text-blue-600 hover:underline text-sm"
                        >
                          View all {vendors.length}
                        </button>
                      )}
                    </div>
                    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                      {(activeTab === 'all' ? vendors.slice(0, 3) : vendors).map((vendor) => (
                        <VendorCard key={vendor.id} vendor={vendor} />
                      ))}
                    </div>
                  </div>
                )}
              </div>
            )}
          </>
        ) : (
          /* Empty Search State */
          <div className="text-center py-16">
            <Search className="h-24 w-24 text-gray-300 mx-auto mb-6" />
            <h2 className="text-xl font-semibold text-gray-900 mb-2">What are you looking for?</h2>
            <p className="text-gray-600 mb-6">
              Search for products, vendors, services, and more
            </p>
            <div className="flex flex-wrap gap-2 justify-center">
              {['Electronics', 'Fashion', 'Home', 'Services', 'Events'].map((term) => (
                <button
                  key={term}
                  onClick={() => {
                    setSearchQuery(term);
                    setSearchParams({ q: term });
                    performSearch(term);
                  }}
                  className="px-4 py-2 bg-white border rounded-full hover:bg-blue-50 hover:border-blue-300 transition"
                >
                  {term}
                </button>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

// Product Card Component
function ProductCard({ product }: { product: Product }) {
  return (
    <Link to={`/products/${product.slug}`}>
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
              <ShoppingBag className="h-12 w-12 text-gray-400" />
            </div>
          )}
        </div>
        <CardContent className="p-3">
          <p className="text-xs text-gray-500 mb-1">{product.vendor_name}</p>
          <h3 className="font-medium text-gray-900 line-clamp-2 text-sm mb-2">
            {product.name}
          </h3>
          <div className="flex items-center gap-1 mb-2">
            <div className="flex">
              {[...Array(5)].map((_, i) => (
                <Star
                  key={i}
                  className={`h-3 w-3 ${
                    i < Math.floor(product.rating || 0)
                      ? 'fill-yellow-400 text-yellow-400'
                      : 'text-gray-300'
                  }`}
                />
              ))}
            </div>
          </div>
          <div className="flex items-center gap-2">
            <span className="font-bold text-gray-900">€{product.price}</span>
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

// Vendor Card Component
function VendorCard({ vendor }: { vendor: Vendor }) {
  return (
    <Link to={`/vendors/${vendor.slug}`}>
      <Card className="group hover:shadow-lg transition-shadow overflow-hidden">
        <div className="aspect-video bg-gray-100 overflow-hidden">
          {vendor.banner_image ? (
            <img
              src={vendor.banner_image}
              alt={vendor.store_name}
              className="w-full h-full object-cover group-hover:scale-105 transition-transform"
            />
          ) : vendor.logo ? (
            <img
              src={vendor.logo}
              alt={vendor.store_name}
              className="w-full h-full object-cover"
            />
          ) : (
            <div className="w-full h-full flex items-center justify-center bg-gray-200">
              <Store className="h-12 w-12 text-gray-400" />
            </div>
          )}
        </div>
        <CardContent className="p-4">
          <h3 className="font-semibold text-gray-900 mb-1">{vendor.store_name}</h3>
          <p className="text-sm text-gray-500 line-clamp-2 mb-2">
            {vendor.short_description}
          </p>
          {vendor.rating > 0 && (
            <div className="flex items-center gap-1">
              <Star className="h-4 w-4 fill-yellow-400 text-yellow-400" />
              <span className="text-sm font-medium">{vendor.rating.toFixed(1)}</span>
              <span className="text-sm text-gray-500">({vendor.total_reviews})</span>
            </div>
          )}
        </CardContent>
      </Card>
    </Link>
  );
}
