import Link from 'next/link';

export default function HeroSection() {
  return (
    <section className="bg-gradient-to-br from-primary-600 to-primary-800 text-white py-20">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid lg:grid-cols-2 gap-12 items-center">
          <div>
            <h2 className="text-4xl lg:text-5xl font-bold mb-6">
              Win More Grants with AI-Powered Writing
            </h2>
            <p className="text-xl text-primary-100 mb-8">
              Leverage expert grant writing methodology to create compelling proposals
              that get funded. Based on proven techniques that have secured millions in grants.
            </p>
            <div className="flex gap-4">
              <Link
                href="/signup"
                className="bg-white text-primary-700 px-6 py-3 rounded-lg font-semibold hover:bg-primary-50 transition-colors"
              >
                Start Writing Grants
              </Link>
              <Link
                href="/guide"
                className="border-2 border-white text-white px-6 py-3 rounded-lg font-semibold hover:bg-white/10 transition-colors"
              >
                Learn More
              </Link>
            </div>
          </div>
          <div className="bg-white/10 backdrop-blur-sm rounded-2xl p-8 border border-white/20">
            <h3 className="text-lg font-semibold mb-4">Grant Readiness Score</h3>
            <div className="flex items-center justify-center mb-6">
              <div className="relative w-40 h-40">
                <svg className="w-full h-full progress-ring" viewBox="0 0 100 100">
                  <circle
                    className="text-white/20"
                    strokeWidth="8"
                    stroke="currentColor"
                    fill="transparent"
                    r="40"
                    cx="50"
                    cy="50"
                  />
                  <circle
                    className="text-white progress-ring-circle"
                    strokeWidth="8"
                    strokeLinecap="round"
                    stroke="currentColor"
                    fill="transparent"
                    r="40"
                    cx="50"
                    cy="50"
                    style={{ strokeDashoffset: '75.36' }}
                  />
                </svg>
                <div className="absolute inset-0 flex items-center justify-center">
                  <span className="text-4xl font-bold">70%</span>
                </div>
              </div>
            </div>
            <p className="text-center text-primary-100">
              Your organization is 70% ready for grant applications
            </p>
          </div>
        </div>
      </div>
    </section>
  );
}
