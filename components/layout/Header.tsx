'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';

export default function Header() {
  const pathname = usePathname();

  const isActive = (path: string) => pathname === path;

  return (
    <header className="bg-white shadow-sm border-b border-gray-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
        <div className="flex items-center justify-between">
          <Link href="/" className="flex items-center gap-3">
            <div className="w-10 h-10 bg-gradient-to-br from-primary-500 to-primary-700 rounded-lg flex items-center justify-center">
              <span className="text-white font-bold text-xl">IG</span>
            </div>
            <div>
              <h1 className="text-xl font-bold text-gray-900">InstaGrants</h1>
              <p className="text-xs text-gray-500">AI-Powered Grant Writing</p>
            </div>
          </Link>
          <nav className="flex items-center gap-6">
            <Link
              href="/#features"
              className="text-sm font-medium text-gray-600 hover:text-primary-600"
            >
              Features
            </Link>
            <Link
              href="/#methodology"
              className="text-sm font-medium text-gray-600 hover:text-primary-600"
            >
              Methodology
            </Link>
            <Link
              href="/pricing"
              className={`text-sm font-medium ${isActive('/pricing') ? 'text-primary-600' : 'text-gray-600 hover:text-primary-600'}`}
            >
              Pricing
            </Link>
            <Link
              href="/login"
              className={`text-sm font-medium ${isActive('/login') ? 'text-primary-600' : 'text-gray-600 hover:text-primary-600'}`}
            >
              Login
            </Link>
            <Link href="/signup" className="btn-primary">
              Get Started
            </Link>
          </nav>
        </div>
      </div>
    </header>
  );
}
