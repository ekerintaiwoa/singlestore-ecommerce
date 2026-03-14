import { useState, useEffect } from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '@/hooks/useAuth';
import { useCart } from '@/hooks/useCart';
import { useLocationContext } from '@/hooks/useLocation';
import { useLanguageContext, SUPPORTED_LANGUAGES } from '@/hooks/useLanguage';
import type { SupportedLanguage } from '@/hooks/useLanguage';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import {
  Search,
  ShoppingCart,
  User,
  Heart,
  Menu,
  X,
  Store,
  Package,
  LogOut,
  MapPin,
  ChevronDown,
  Home,
  Briefcase,
  Megaphone,
  Calendar,
  Grid3X3,
  TrendingUp,
  Sparkles,
} from 'lucide-react';

const categories = [
  { name: 'Electronics', slug: 'electronics', icon: '🔌' },
  { name: 'Fashion', slug: 'fashion', icon: '👕' },
  { name: 'Home & Garden', slug: 'home-garden', icon: '🏠' },
  { name: 'Sports', slug: 'sports', icon: '⚽' },
  { name: 'Books', slug: 'books', icon: '📚' },
  { name: 'Health & Beauty', slug: 'health-beauty', icon: '💄' },
  { name: 'Toys', slug: 'toys', icon: '🧸' },
  { name: 'Automotive', slug: 'automotive', icon: '🚗' },
];

export default function Navbar() {
  const { user, isAuthenticated, logout } = useAuth();
  const { cart } = useCart();
  const { userLocation } = useLocationContext();
  const { currentLanguage, setLanguage } = useLanguageContext();
  const navigate = useNavigate();
  const location = useLocation();
  const [searchQuery, setSearchQuery] = useState('');
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [showCategories, setShowCategories] = useState(false);
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const handleScroll = () => {
      setScrolled(window.scrollY > 10);
    };
    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      navigate(`/search?q=${encodeURIComponent(searchQuery)}`);
      setSearchQuery('');
      setMobileMenuOpen(false);
    }
  };

  const cartItemCount = cart?.item_count || 0;

  const isActive = (path: string) => location.pathname === path;

  return (
    <header className={`sticky top-0 z-50 transition-all duration-300 ${scrolled ? 'shadow-lg' : ''}`}>
      {/* Top Bar */}
      <div className="bg-[#131921] text-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center gap-4 h-16">
            {/* Logo */}
            <Link to="/" className="flex items-center space-x-2 flex-shrink-0">
              <div className="bg-amber-400 p-1.5 rounded">
                <Store className="h-6 w-6 text-[#131921]" />
              </div>
              <span className="text-xl font-bold hidden sm:block">MarketPlace</span>
            </Link>

            {/* Location - Desktop */}
            <div className="hidden lg:flex items-center gap-1 text-sm cursor-pointer hover:opacity-80">
              <MapPin className="h-4 w-4" />
              <div className="leading-tight">
                <span className="text-gray-400 text-xs">Deliver to</span>
                <p className="font-medium text-amber-400 flex items-center">
                  {userLocation ? userLocation.label : 'Your Location'}
                </p>
              </div>
            </div>

            {/* Search Bar */}
            <form onSubmit={handleSearch} className="flex-1 max-w-3xl mx-4">
              <div className="flex">
                <DropdownMenu>
                  <DropdownMenuTrigger asChild>
                    <button className="hidden sm:flex items-center gap-1 px-3 py-2.5 bg-gray-100 text-gray-700 rounded-l-md border-r border-gray-300 hover:bg-gray-200 text-sm">
                      All
                      <ChevronDown className="h-3 w-3" />
                    </button>
                  </DropdownMenuTrigger>
                  <DropdownMenuContent className="w-48">
                    {categories.map((cat) => (
                      <DropdownMenuItem key={cat.slug} onClick={() => navigate(`/category/${cat.slug}`)}>
                        <span className="mr-2">{cat.icon}</span>
                        {cat.name}
                      </DropdownMenuItem>
                    ))}
                  </DropdownMenuContent>
                </DropdownMenu>
                <Input
                  type="text"
                  placeholder="Search products..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="flex-1 rounded-none border-0 focus-visible:ring-0 focus-visible:ring-offset-0 text-gray-900"
                />
                <button
                  type="submit"
                  className="px-4 py-2.5 bg-amber-400 hover:bg-amber-500 rounded-r-md transition-colors"
                >
                  <Search className="h-5 w-5 text-[#131921]" />
                </button>
              </div>
            </form>

            {/* Right Navigation */}
            <div className="flex items-center gap-2 sm:gap-4 ml-4">
              {/* Language Selector */}
              <DropdownMenu>
                <DropdownMenuTrigger asChild>
                  <button className="hidden sm:flex items-center gap-1 hover:border hover:border-white p-1 rounded-sm text-sm font-medium h-full">
                    <span className="text-xl leading-none">{currentLanguage.flag}</span>
                    <span className="font-bold flex items-center">
                      {currentLanguage.code.toUpperCase()}
                      <ChevronDown className="h-4 w-4 ml-0.5" />
                    </span>
                  </button>
                </DropdownMenuTrigger>
                <DropdownMenuContent className="w-48">
                  {SUPPORTED_LANGUAGES.map((lang) => (
                    <DropdownMenuItem
                      key={lang.code}
                      onClick={() => setLanguage(lang.code as SupportedLanguage)}
                      className="flex items-center justify-between"
                    >
                      <span className="flex items-center gap-2">
                        {lang.flag} {lang.name}
                      </span>
                      {currentLanguage.code === lang.code && (
                        <div className="h-2 w-2 rounded-full bg-blue-600" />
                      )}
                    </DropdownMenuItem>
                  ))}
                </DropdownMenuContent>
              </DropdownMenu>

              {/* Account */}
              <DropdownMenu>
                <DropdownMenuTrigger asChild>
                  <button className="hidden sm:flex flex-col items-start leading-tight hover:opacity-80">
                    <span className="text-xs text-gray-400">
                      {isAuthenticated ? 'Hello,' : 'Hello, Sign in'}
                    </span>
                    <span className="font-medium text-sm">Account & Lists</span>
                  </button>
                </DropdownMenuTrigger>
                <DropdownMenuContent className="w-64" align="end">
                  {isAuthenticated ? (
                    <>
                      <div className="p-3 border-b">
                        <p className="font-medium">{user?.full_name}</p>
                        <p className="text-sm text-gray-500">{user?.email}</p>
                      </div>
                      <DropdownMenuItem onClick={() => navigate('/profile')}>
                        <User className="mr-2 h-4 w-4" />
                        Your Profile
                      </DropdownMenuItem>
                      <DropdownMenuItem onClick={() => navigate('/orders')}>
                        <Package className="mr-2 h-4 w-4" />
                        Your Orders
                      </DropdownMenuItem>
                      <DropdownMenuItem onClick={() => navigate('/wishlist')}>
                        <Heart className="mr-2 h-4 w-4" />
                        Your Wishlist
                      </DropdownMenuItem>
                      <DropdownMenuSeparator />
                      <DropdownMenuItem onClick={logout}>
                        <LogOut className="mr-2 h-4 w-4" />
                        Sign Out
                      </DropdownMenuItem>
                    </>
                  ) : (
                    <>
                      <div className="p-4 text-center">
                        <Button onClick={() => navigate('/login')} className="w-full mb-2">
                          Sign In
                        </Button>
                        <p className="text-sm text-gray-500">
                          New customer?{' '}
                          <Link to="/register" className="text-blue-600 hover:underline">
                            Start here
                          </Link>
                        </p>
                      </div>
                    </>
                  )}
                </DropdownMenuContent>
              </DropdownMenu>

              {/* Returns & Orders - Desktop */}
              <Link to="/orders" className="hidden sm:flex flex-col items-start leading-tight hover:opacity-80">
                <span className="text-xs text-gray-400">Returns</span>
                <span className="font-medium text-sm">& Orders</span>
              </Link>

              {/* Cart */}
              <Link to="/cart" className="relative flex items-end gap-1 hover:opacity-80">
                <div className="relative">
                  <ShoppingCart className="h-8 w-8" />
                  {cartItemCount > 0 && (
                    <span className="absolute -top-1 left-1/2 -translate-x-1/2 bg-amber-400 text-[#131921] text-xs font-bold rounded-full h-5 w-5 flex items-center justify-center">
                      {cartItemCount > 99 ? '99+' : cartItemCount}
                    </span>
                  )}
                </div>
                <span className="hidden sm:block font-medium text-sm mb-1">Cart</span>
              </Link>

              {/* Mobile Menu Button */}
              <button
                className="sm:hidden p-2"
                onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              >
                {mobileMenuOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Secondary Navigation */}
      <nav className="bg-[#232f3e] text-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center gap-1 h-10 overflow-x-auto scrollbar-hide">
            {/* All Categories */}
            <button
              className="flex items-center gap-1 px-2 py-1.5 hover:border hover:border-white rounded-sm whitespace-nowrap"
              onMouseEnter={() => setShowCategories(true)}
              onMouseLeave={() => setShowCategories(false)}
            >
              <Menu className="h-4 w-4" />
              <span className="text-sm font-medium">All</span>
            </button>

            {/* Main Links */}
            <Link
              to="/"
              className={`px-3 py-1.5 hover:border hover:border-white rounded-sm text-sm whitespace-nowrap ${isActive('/') ? 'border border-white' : ''}`}
            >
              <Home className="h-4 w-4 inline mr-1" />
              Home
            </Link>
            <Link
              to="/products"
              className={`px-3 py-1.5 hover:border hover:border-white rounded-sm text-sm whitespace-nowrap ${isActive('/products') ? 'border border-white' : ''}`}
            >
              <Sparkles className="h-4 w-4 inline mr-1" />
              Deals
            </Link>
            <Link
              to="/products?bestsellers=true"
              className="px-3 py-1.5 hover:border hover:border-white rounded-sm text-sm whitespace-nowrap"
            >
              <TrendingUp className="h-4 w-4 inline mr-1" />
              Bestsellers
            </Link>

            {/* Categories Dropdown */}
            <div className="relative group">
              <button className="flex items-center gap-1 px-3 py-1.5 hover:border hover:border-white rounded-sm text-sm whitespace-nowrap">
                <Grid3X3 className="h-4 w-4" />
                Categories
                <ChevronDown className="h-4 w-4" />
              </button>
              <div className="absolute top-full left-0 w-48 bg-white text-gray-900 shadow-xl rounded-b-md hidden group-hover:block z-50">
                <div className="py-2">
                  {['Electronics', 'Fashion', 'Home & Garden', 'Sports', 'Books', 'Health & Beauty', 'Toys', 'Automotive'].map((category) => (
                    <button
                      key={category}
                      onClick={() => navigate(`/search?q=${encodeURIComponent(category)}`)}
                      className="block px-4 py-2 hover:bg-gray-100 w-full text-left"
                    >
                      {category}
                    </button>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </div>
      </nav>

      {/* Categories Mega Menu */}
      {showCategories && (
        <div
          className="absolute top-full left-0 w-full bg-white shadow-2xl z-40"
          onMouseEnter={() => setShowCategories(true)}
          onMouseLeave={() => setShowCategories(false)}
        >
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
            <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-8 gap-4">
              {categories.map((cat) => (
                <Link
                  key={cat.slug}
                  to={`/category/${cat.slug}`}
                  className="flex flex-col items-center p-4 rounded-lg hover:bg-gray-50 transition-colors"
                >
                  <span className="text-4xl mb-2">{cat.icon}</span>
                  <span className="text-sm font-medium text-gray-700 text-center">{cat.name}</span>
                </Link>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Mobile Menu */}
      {mobileMenuOpen && (
        <div className="sm:hidden fixed inset-0 z-50 bg-black bg-opacity-50" onClick={() => setMobileMenuOpen(false)}>
          <div className="absolute right-0 top-0 h-full w-80 bg-white shadow-xl overflow-y-auto" onClick={(e) => e.stopPropagation()}>
            {/* Mobile Header */}
            <div className="bg-[#232f3e] text-white p-4 flex items-center justify-between">
              <div className="flex items-center gap-2">
                <User className="h-6 w-6" />
                <span className="font-medium">
                  {isAuthenticated ? user?.full_name : 'Hello, Sign in'}
                </span>
              </div>
              <button onClick={() => setMobileMenuOpen(false)}>
                <X className="h-6 w-6" />
              </button>
            </div>

            {/* Mobile Search */}
            <form onSubmit={handleSearch} className="p-4 border-b">
              <div className="relative">
                <Input
                  type="text"
                  placeholder="Search..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  className="w-full pr-10"
                />
                <button type="submit" className="absolute right-3 top-1/2 -translate-y-1/2">
                  <Search className="h-5 w-5 text-gray-400" />
                </button>
              </div>
            </form>

            {/* Mobile Navigation */}
            <nav className="p-4 space-y-1">
              <p className="text-sm font-bold text-gray-500 uppercase mb-2">Shop By</p>
              <Link to="/" className="flex items-center gap-3 p-3 hover:bg-gray-100 rounded" onClick={() => setMobileMenuOpen(false)}>
                <Home className="h-5 w-5" /> Home
              </Link>
              <Link to="/products" className="flex items-center gap-3 p-3 hover:bg-gray-100 rounded" onClick={() => setMobileMenuOpen(false)}>
                <Sparkles className="h-5 w-5" /> Deals
              </Link>
              <Link to="/products?bestsellers=true" className="flex items-center gap-3 p-3 hover:bg-gray-100 rounded" onClick={() => setMobileMenuOpen(false)}>
                <TrendingUp className="h-5 w-5" /> Bestsellers
              </Link>


              {isAuthenticated && (
                <>
                  <p className="text-sm font-bold text-gray-500 uppercase mt-4 mb-2">Your Account</p>
                  <Link to="/profile" className="flex items-center gap-3 p-3 hover:bg-gray-100 rounded" onClick={() => setMobileMenuOpen(false)}>
                    <User className="h-5 w-5" /> Profile
                  </Link>
                  <Link to="/orders" className="flex items-center gap-3 p-3 hover:bg-gray-100 rounded" onClick={() => setMobileMenuOpen(false)}>
                    <Package className="h-5 w-5" /> Orders
                  </Link>
                  <Link to="/wishlist" className="flex items-center gap-3 p-3 hover:bg-gray-100 rounded" onClick={() => setMobileMenuOpen(false)}>
                    <Heart className="h-5 w-5" /> Wishlist
                  </Link>
                  <button onClick={logout} className="flex items-center gap-3 p-3 hover:bg-gray-100 rounded w-full text-left">
                    <LogOut className="h-5 w-5" /> Sign Out
                  </button>
                </>
              )}
            </nav>
          </div>
        </div>
      )}
    </header>
  );
}
