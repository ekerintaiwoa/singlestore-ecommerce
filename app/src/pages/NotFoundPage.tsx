import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/button';
import { Home, Search, ArrowLeft, ShoppingBag, HelpCircle } from 'lucide-react';

export default function NotFoundPage() {
  return (
    <div className="min-h-screen bg-gray-50 flex items-center justify-center py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-2xl w-full text-center">
        {/* 404 Illustration */}
        <div className="mb-8">
          <div className="relative inline-block">
            <div className="w-40 h-40 bg-blue-100 rounded-full flex items-center justify-center mx-auto">
              <span className="text-7xl font-bold text-blue-600">404</span>
            </div>
            <div className="absolute -bottom-2 -right-2 w-16 h-16 bg-amber-100 rounded-full flex items-center justify-center">
              <Search className="h-8 w-8 text-amber-600" />
            </div>
          </div>
        </div>

        {/* Content */}
        <h1 className="text-4xl font-bold text-gray-900 mb-4">
          Page Not Found
        </h1>
        <p className="text-lg text-gray-600 mb-8 max-w-md mx-auto">
          Oops! The page you're looking for doesn't exist or has been moved. 
          Let's get you back on track.
        </p>

        {/* Quick Links */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          <Link to="/">
            <div className="p-4 bg-white rounded-xl shadow-sm hover:shadow-md transition-shadow text-center group">
              <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-3 group-hover:bg-blue-200 transition">
                <Home className="h-6 w-6 text-blue-600" />
              </div>
              <p className="font-medium text-gray-900">Home</p>
            </div>
          </Link>
          <Link to="/products">
            <div className="p-4 bg-white rounded-xl shadow-sm hover:shadow-md transition-shadow text-center group">
              <div className="w-12 h-12 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-3 group-hover:bg-green-200 transition">
                <ShoppingBag className="h-6 w-6 text-green-600" />
              </div>
              <p className="font-medium text-gray-900">Products</p>
            </div>
          </Link>
          <Link to="/vendors">
            <div className="p-4 bg-white rounded-xl shadow-sm hover:shadow-md transition-shadow text-center group">
              <div className="w-12 h-12 bg-purple-100 rounded-full flex items-center justify-center mx-auto mb-3 group-hover:bg-purple-200 transition">
                <Search className="h-6 w-6 text-purple-600" />
              </div>
              <p className="font-medium text-gray-900">Vendors</p>
            </div>
          </Link>
          <Link to="/help">
            <div className="p-4 bg-white rounded-xl shadow-sm hover:shadow-md transition-shadow text-center group">
              <div className="w-12 h-12 bg-amber-100 rounded-full flex items-center justify-center mx-auto mb-3 group-hover:bg-amber-200 transition">
                <HelpCircle className="h-6 w-6 text-amber-600" />
              </div>
              <p className="font-medium text-gray-900">Help</p>
            </div>
          </Link>
        </div>

        {/* Actions */}
        <div className="flex flex-col sm:flex-row gap-4 justify-center">
          <Button 
            onClick={() => window.history.back()}
            variant="outline"
            size="lg"
            className="gap-2"
          >
            <ArrowLeft className="h-5 w-5" />
            Go Back
          </Button>
          <Link to="/">
            <Button 
              size="lg"
              className="bg-blue-600 hover:bg-blue-700 gap-2"
            >
              <Home className="h-5 w-5" />
              Back to Home
            </Button>
          </Link>
        </div>

        {/* Popular Categories */}
        <div className="mt-12">
          <p className="text-sm text-gray-500 mb-4">Popular Categories</p>
          <div className="flex flex-wrap gap-2 justify-center">
            {['Electronics', 'Fashion', 'Home & Garden', 'Sports', 'Health & Beauty'].map((cat) => (
              <Link
                key={cat}
                to={`/products?category=${cat.toLowerCase().replace(/ & /g, '-').replace(/ /g, '-')}`}
                className="px-4 py-2 bg-white border rounded-full text-sm hover:bg-blue-50 hover:border-blue-300 transition"
              >
                {cat}
              </Link>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
