import { Link } from 'react-router-dom';
import { 
  Store, 
  Mail, 
  Phone, 
  MapPin, 
  Facebook, 
  Twitter, 
  Instagram, 
  Youtube,
  CreditCard,
  Truck,
  Shield,
  Headphones,
  ChevronUp
} from 'lucide-react';
import { Button } from '@/components/ui/button';

export default function Footer() {
  const scrollToTop = () => {
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  return (
    <footer className="bg-[#232f3e] text-white">
      {/* Back to Top */}
      <button
        onClick={scrollToTop}
        className="w-full bg-[#37475a] hover:bg-[#485769] py-4 text-sm font-medium transition-colors"
      >
        <ChevronUp className="h-4 w-4 inline mr-2" />
        Back to top
      </button>

      {/* Features */}
      <div className="bg-[#232f3e] border-b border-gray-600">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
            <div className="flex items-center gap-3">
              <Truck className="h-8 w-8 text-amber-400" />
              <div>
                <p className="font-medium">Free Shipping</p>
                <p className="text-sm text-gray-400">On orders over €50</p>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <CreditCard className="h-8 w-8 text-amber-400" />
              <div>
                <p className="font-medium">Secure Payment</p>
                <p className="text-sm text-gray-400">100% secure checkout</p>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <Shield className="h-8 w-8 text-amber-400" />
              <div>
                <p className="font-medium">Money Back</p>
                <p className="text-sm text-gray-400">30-day guarantee</p>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <Headphones className="h-8 w-8 text-amber-400" />
              <div>
                <p className="font-medium">24/7 Support</p>
                <p className="text-sm text-gray-400">Dedicated support</p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Main Footer */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
          {/* Get to Know Us */}
          <div>
            <h3 className="font-bold mb-4">Get to Know Us</h3>
            <ul className="space-y-2">
              <li>
                <Link to="/about" className="text-sm text-gray-300 hover:text-white transition">
                  About Us
                </Link>
              </li>
              <li>
                <Link to="/careers" className="text-sm text-gray-300 hover:text-white transition">
                  Careers
                </Link>
              </li>
              <li>
                <Link to="/press" className="text-sm text-gray-300 hover:text-white transition">
                  Press Releases
                </Link>
              </li>
              <li>
                <Link to="/blog" className="text-sm text-gray-300 hover:text-white transition">
                  Blog
                </Link>
              </li>
            </ul>
          </div>

          {/* Make Money with Us */}
          <div>
            <h3 className="font-bold mb-4">Make Money with Us</h3>
            <ul className="space-y-2">
              <li>
                <Link to="/sell" className="text-sm text-gray-300 hover:text-white transition">
                  Sell on MarketPlace
                </Link>
              </li>
              <li>
                <Link to="/vendor/register" className="text-sm text-gray-300 hover:text-white transition">
                  Become a Vendor
                </Link>
              </li>
              <li>
                <Link to="/services/register" className="text-sm text-gray-300 hover:text-white transition">
                  Register Your Service
                </Link>
              </li>
              <li>
                <Link to="/advertise" className="text-sm text-gray-300 hover:text-white transition">
                  Advertise Your Products
                </Link>
              </li>
              <li>
                <Link to="/events/create" className="text-sm text-gray-300 hover:text-white transition">
                  Host an Event
                </Link>
              </li>
            </ul>
          </div>

          {/* Payment Products */}
          <div>
            <h3 className="font-bold mb-4">Payment Products</h3>
            <ul className="space-y-2">
              <li>
                <Link to="/wallet" className="text-sm text-gray-300 hover:text-white transition">
                  MarketPlace Wallet
                </Link>
              </li>
              <li>
                <Link to="/rewards" className="text-sm text-gray-300 hover:text-white transition">
                  Shop with Points
                </Link>
              </li>
              <li>
                <Link to="/reload-balance" className="text-sm text-gray-300 hover:text-white transition">
                  Reload Your Balance
                </Link>
              </li>
              <li>
                <Link to="/currency-converter" className="text-sm text-gray-300 hover:text-white transition">
                  Currency Converter
                </Link>
              </li>
            </ul>
          </div>

          {/* Let Us Help You */}
          <div>
            <h3 className="font-bold mb-4">Let Us Help You</h3>
            <ul className="space-y-2">
              <li>
                <Link to="/account" className="text-sm text-gray-300 hover:text-white transition">
                  Your Account
                </Link>
              </li>
              <li>
                <Link to="/orders" className="text-sm text-gray-300 hover:text-white transition">
                  Your Orders
                </Link>
              </li>
              <li>
                <Link to="/shipping" className="text-sm text-gray-300 hover:text-white transition">
                  Shipping Rates & Policies
                </Link>
              </li>
              <li>
                <Link to="/returns" className="text-sm text-gray-300 hover:text-white transition">
                  Returns & Replacements
                </Link>
              </li>
              <li>
                <Link to="/help" className="text-sm text-gray-300 hover:text-white transition">
                  Help Center
                </Link>
              </li>
            </ul>
          </div>
        </div>

        {/* Newsletter */}
        <div className="mt-12 pt-8 border-t border-gray-600">
          <div className="flex flex-col md:flex-row items-center justify-between gap-6">
            <div className="flex items-center gap-4">
              <Link to="/" className="flex items-center space-x-2">
                <div className="bg-amber-400 p-1.5 rounded">
                  <Store className="h-6 w-6 text-[#232f3e]" />
                </div>
                <span className="text-xl font-bold">MarketPlace</span>
              </Link>
            </div>
            
            <div className="flex-1 max-w-md">
              <p className="text-sm text-gray-300 mb-2">Subscribe to our newsletter</p>
              <div className="flex gap-2">
                <input
                  type="email"
                  placeholder="Enter your email"
                  className="flex-1 px-4 py-2 rounded text-gray-900"
                />
                <Button className="bg-amber-400 hover:bg-amber-500 text-[#232f3e] font-medium">
                  Subscribe
                </Button>
              </div>
            </div>

            <div className="flex space-x-4">
              <a href="#" className="w-10 h-10 rounded-full bg-gray-700 flex items-center justify-center hover:bg-amber-400 hover:text-[#232f3e] transition">
                <Facebook className="h-5 w-5" />
              </a>
              <a href="#" className="w-10 h-10 rounded-full bg-gray-700 flex items-center justify-center hover:bg-amber-400 hover:text-[#232f3e] transition">
                <Twitter className="h-5 w-5" />
              </a>
              <a href="#" className="w-10 h-10 rounded-full bg-gray-700 flex items-center justify-center hover:bg-amber-400 hover:text-[#232f3e] transition">
                <Instagram className="h-5 w-5" />
              </a>
              <a href="#" className="w-10 h-10 rounded-full bg-gray-700 flex items-center justify-center hover:bg-amber-400 hover:text-[#232f3e] transition">
                <Youtube className="h-5 w-5" />
              </a>
            </div>
          </div>
        </div>

        {/* Contact Info */}
        <div className="mt-8 pt-8 border-t border-gray-600">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 text-sm text-gray-300">
            <div className="flex items-center gap-3">
              <MapPin className="h-5 w-5 text-amber-400" />
              <span>123 Market Street, Suite 100, San Francisco, CA 94105</span>
            </div>
            <div className="flex items-center gap-3">
              <Phone className="h-5 w-5 text-amber-400" />
              <span>+1 (555) 123-4567</span>
            </div>
            <div className="flex items-center gap-3">
              <Mail className="h-5 w-5 text-amber-400" />
              <span>support@marketplace.com</span>
            </div>
          </div>
        </div>
      </div>

      {/* Bottom Bar */}
      <div className="bg-[#131921] py-6">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col md:flex-row justify-between items-center gap-4">
            <p className="text-sm text-gray-400">
              © {new Date().getFullYear()} MarketPlace. All rights reserved.
            </p>
            <div className="flex flex-wrap justify-center gap-4 text-sm text-gray-400">
              <Link to="/privacy" className="hover:text-white transition">Privacy Policy</Link>
              <Link to="/terms" className="hover:text-white transition">Terms of Service</Link>
              <Link to="/cookies" className="hover:text-white transition">Cookie Policy</Link>
              <Link to="/sitemap" className="hover:text-white transition">Sitemap</Link>
            </div>
          </div>
        </div>
      </div>
    </footer>
  );
}
