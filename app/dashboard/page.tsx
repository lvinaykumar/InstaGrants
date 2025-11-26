'use client';

import Link from 'next/link';

export default function DashboardPage() {
  return (
    <div className="min-h-screen bg-gray-50">
      {/* Dashboard Header */}
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <Link href="/" className="flex items-center gap-3">
              <div className="w-10 h-10 bg-gradient-to-br from-primary-500 to-primary-700 rounded-lg flex items-center justify-center">
                <span className="text-white font-bold text-xl">IG</span>
              </div>
              <span className="text-xl font-bold text-gray-900">InstaGrants</span>
            </Link>
            <div className="flex items-center gap-4">
              <span className="text-sm text-gray-600">Demo Organization</span>
              <Link href="/login" className="text-sm text-gray-500 hover:text-gray-700">
                Sign Out
              </Link>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Welcome Banner */}
        <div className="bg-gradient-to-r from-primary-600 to-primary-700 rounded-xl p-6 text-white mb-8">
          <h1 className="text-2xl font-bold mb-2">Welcome to InstaGrants!</h1>
          <p className="text-primary-100">Let&apos;s get started by completing your organization profile.</p>
        </div>

        {/* Quick Stats */}
        <div className="grid md:grid-cols-4 gap-6 mb-8">
          <div className="metric-card">
            <div className="metric-label">Active Grants</div>
            <div className="metric-value">0</div>
          </div>
          <div className="metric-card">
            <div className="metric-label">Pending</div>
            <div className="metric-value">0</div>
          </div>
          <div className="metric-card">
            <div className="metric-label">Funded</div>
            <div className="metric-value">$0</div>
          </div>
          <div className="metric-card">
            <div className="metric-label">Readiness Score</div>
            <div className="metric-value">--</div>
          </div>
        </div>

        {/* Main Content */}
        <div className="grid lg:grid-cols-3 gap-8">
          {/* Getting Started */}
          <div className="lg:col-span-2 space-y-6">
            <div className="bg-white rounded-xl shadow-sm p-6">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">Getting Started</h2>
              <div className="space-y-4">
                <div className="flex items-center gap-4 p-4 bg-gray-50 rounded-lg">
                  <div className="w-8 h-8 bg-primary-100 rounded-full flex items-center justify-center text-primary-600 font-semibold">1</div>
                  <div className="flex-1">
                    <h3 className="font-medium text-gray-900">Complete Organization Profile</h3>
                    <p className="text-sm text-gray-500">Add your mission, history, and contact details</p>
                  </div>
                  <button className="btn-primary text-sm">Start</button>
                </div>
                <div className="flex items-center gap-4 p-4 bg-gray-50 rounded-lg opacity-60">
                  <div className="w-8 h-8 bg-gray-200 rounded-full flex items-center justify-center text-gray-500 font-semibold">2</div>
                  <div className="flex-1">
                    <h3 className="font-medium text-gray-900">Upload Documents</h3>
                    <p className="text-sm text-gray-500">501(c)(3) letter, bylaws, financials</p>
                  </div>
                  <span className="text-sm text-gray-400">Locked</span>
                </div>
                <div className="flex items-center gap-4 p-4 bg-gray-50 rounded-lg opacity-60">
                  <div className="w-8 h-8 bg-gray-200 rounded-full flex items-center justify-center text-gray-500 font-semibold">3</div>
                  <div className="flex-1">
                    <h3 className="font-medium text-gray-900">Find Matching Grants</h3>
                    <p className="text-sm text-gray-500">AI-powered funder matching</p>
                  </div>
                  <span className="text-sm text-gray-400">Locked</span>
                </div>
              </div>
            </div>

            {/* Recent Activity */}
            <div className="bg-white rounded-xl shadow-sm p-6">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">Recent Activity</h2>
              <div className="text-center py-8 text-gray-500">
                <p>No activity yet. Complete your profile to get started!</p>
              </div>
            </div>
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Quick Actions */}
            <div className="bg-white rounded-xl shadow-sm p-6">
              <h2 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h2>
              <div className="space-y-3">
                <button className="w-full text-left p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors">
                  <span className="font-medium text-gray-900">+ New Grant Proposal</span>
                </button>
                <button className="w-full text-left p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors">
                  <span className="font-medium text-gray-900">Search Funders</span>
                </button>
                <button className="w-full text-left p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors">
                  <span className="font-medium text-gray-900">View Templates</span>
                </button>
              </div>
            </div>

            {/* Help */}
            <div className="bg-primary-50 rounded-xl p-6">
              <h3 className="font-semibold text-gray-900 mb-2">Need Help?</h3>
              <p className="text-sm text-gray-600 mb-4">Check out our grant writing guide or contact support.</p>
              <Link href="/guide" className="text-primary-600 text-sm font-medium hover:underline">
                View Guide →
              </Link>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
