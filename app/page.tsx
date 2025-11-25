'use client';

export default function Home() {
  return (
    <div className="min-h-screen">
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-gradient-to-br from-primary-500 to-primary-700 rounded-lg flex items-center justify-center">
                <span className="text-white font-bold text-xl">IG</span>
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900">InstaGrants</h1>
                <p className="text-xs text-gray-500">AI-Powered Grant Writing</p>
              </div>
            </div>
            <nav className="flex items-center gap-6">
              <a href="#features" className="text-sm font-medium text-gray-600 hover:text-primary-600">Features</a>
              <a href="#methodology" className="text-sm font-medium text-gray-600 hover:text-primary-600">Methodology</a>
              <a href="#pricing" className="text-sm font-medium text-gray-600 hover:text-primary-600">Pricing</a>
              <button className="btn-primary">Get Started</button>
            </nav>
          </div>
        </div>
      </header>

      {/* Hero Section */}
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
                <button className="bg-white text-primary-700 px-6 py-3 rounded-lg font-semibold hover:bg-primary-50 transition-colors">
                  Start Writing Grants
                </button>
                <button className="border-2 border-white text-white px-6 py-3 rounded-lg font-semibold hover:bg-white/10 transition-colors">
                  Watch Demo
                </button>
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
              <p className="text-center text-primary-100">Your organization is 70% ready for grant applications</p>
            </div>
          </div>
        </div>
      </section>

      {/* Stats Section */}
      <section className="py-12 bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-8">
            <div className="text-center">
              <div className="text-4xl font-bold text-primary-600">3,000+</div>
              <div className="text-sm text-gray-600 mt-1">Nonprofits Served Annually</div>
            </div>
            <div className="text-center">
              <div className="text-4xl font-bold text-primary-600">$10M+</div>
              <div className="text-sm text-gray-600 mt-1">Grants Secured</div>
            </div>
            <div className="text-center">
              <div className="text-4xl font-bold text-primary-600">25+</div>
              <div className="text-sm text-gray-600 mt-1">Years of Expertise</div>
            </div>
            <div className="text-center">
              <div className="text-4xl font-bold text-primary-600">8</div>
              <div className="text-sm text-gray-600 mt-1">Proposal Sections Covered</div>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section id="features" className="py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold text-gray-900 mb-4">
              Everything You Need to Write Winning Grants
            </h2>
            <p className="text-lg text-gray-600 max-w-2xl mx-auto">
              From readiness assessment to proposal submission, we guide you through every step
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
            {/* Feature Cards */}
            <div className="grant-card">
              <div className="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center mb-4">
                <svg className="w-6 h-6 text-primary-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <h3 className="text-lg font-semibold text-gray-900 mb-2">Grant Readiness Assessment</h3>
              <p className="text-gray-600">Evaluate your organization&apos;s readiness with our 12-action checklist to position for funding in 90 days.</p>
            </div>

            <div className="grant-card">
              <div className="w-12 h-12 bg-secondary-100 rounded-lg flex items-center justify-center mb-4">
                <svg className="w-6 h-6 text-secondary-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
                </svg>
              </div>
              <h3 className="text-lg font-semibold text-gray-900 mb-2">AI Proposal Generator</h3>
              <p className="text-gray-600">Generate all 8 standard sections of a grant proposal with AI assistance based on expert methodology.</p>
            </div>

            <div className="grant-card">
              <div className="w-12 h-12 bg-amber-100 rounded-lg flex items-center justify-center mb-4">
                <svg className="w-6 h-6 text-amber-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
                </svg>
              </div>
              <h3 className="text-lg font-semibold text-gray-900 mb-2">Funder Matching</h3>
              <p className="text-gray-600">Find the right funders for your mission across government, private foundations, and corporate sources.</p>
            </div>

            <div className="grant-card">
              <div className="w-12 h-12 bg-violet-100 rounded-lg flex items-center justify-center mb-4">
                <svg className="w-6 h-6 text-violet-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                </svg>
              </div>
              <h3 className="text-lg font-semibold text-gray-900 mb-2">Statement of Need Builder</h3>
              <p className="text-gray-600">Create research-backed need statements with current statistics and compelling narratives.</p>
            </div>

            <div className="grant-card">
              <div className="w-12 h-12 bg-cyan-100 rounded-lg flex items-center justify-center mb-4">
                <svg className="w-6 h-6 text-cyan-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />
                </svg>
              </div>
              <h3 className="text-lg font-semibold text-gray-900 mb-2">Grant Calendar</h3>
              <p className="text-gray-600">Track deadlines, submission status, and follow-ups with our integrated grant management calendar.</p>
            </div>

            <div className="grant-card">
              <div className="w-12 h-12 bg-pink-100 rounded-lg flex items-center justify-center mb-4">
                <svg className="w-6 h-6 text-pink-600" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z" />
                </svg>
              </div>
              <h3 className="text-lg font-semibold text-gray-900 mb-2">Expert Review</h3>
              <p className="text-gray-600">Get your proposals reviewed by grant writing experts with 25+ years of experience winning grants.</p>
            </div>
          </div>
        </div>
      </section>

      {/* Methodology Section */}
      <section id="methodology" className="py-20 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold text-gray-900 mb-4">
              The 8 Standard Sections of a Grant Proposal
            </h2>
            <p className="text-lg text-gray-600 max-w-2xl mx-auto">
              Based on proven methodology from Dewlyn Nonprofit Services
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            {[
              { num: 1, title: 'Abstract', desc: 'Executive summary of your proposal' },
              { num: 2, title: 'Statement of Need', desc: 'Research-backed problem definition' },
              { num: 3, title: 'Organization History', desc: 'Your track record and credibility' },
              { num: 4, title: 'Program Description', desc: 'Methodology and target population' },
              { num: 5, title: 'Goals & Objectives', desc: 'Measurable outcomes and metrics' },
              { num: 6, title: 'Evaluation Plan', desc: 'How you will measure success' },
              { num: 7, title: 'Budget', desc: 'Detailed financial breakdown' },
              { num: 8, title: 'Sustainability', desc: 'Long-term funding strategy' },
            ].map((section) => (
              <div key={section.num} className="section-card text-center">
                <div className="w-12 h-12 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-3">
                  <span className="text-xl font-bold text-primary-600">{section.num}</span>
                </div>
                <h3 className="font-semibold text-gray-900 mb-1">{section.title}</h3>
                <p className="text-sm text-gray-600">{section.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 bg-gradient-to-br from-primary-600 to-primary-800 text-white">
        <div className="max-w-4xl mx-auto text-center px-4 sm:px-6 lg:px-8">
          <h2 className="text-3xl font-bold mb-4">Ready to Win More Grants?</h2>
          <p className="text-xl text-primary-100 mb-8">
            Join thousands of nonprofit leaders who have secured millions in funding
          </p>
          <div className="flex justify-center gap-4">
            <button className="bg-white text-primary-700 px-8 py-3 rounded-lg font-semibold hover:bg-primary-50 transition-colors">
              Start Free Trial
            </button>
            <button className="border-2 border-white text-white px-8 py-3 rounded-lg font-semibold hover:bg-white/10 transition-colors">
              Schedule Demo
            </button>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-gray-900 text-gray-400 py-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid md:grid-cols-4 gap-8">
            <div>
              <div className="flex items-center gap-2 mb-4">
                <div className="w-8 h-8 bg-primary-500 rounded-lg flex items-center justify-center">
                  <span className="text-white font-bold">IG</span>
                </div>
                <span className="text-white font-semibold">InstaGrants</span>
              </div>
              <p className="text-sm">
                AI-powered grant writing based on expert methodology from Dewlyn Nonprofit Services.
              </p>
            </div>
            <div>
              <h4 className="text-white font-semibold mb-4">Product</h4>
              <ul className="space-y-2 text-sm">
                <li><a href="#" className="hover:text-white">Features</a></li>
                <li><a href="#" className="hover:text-white">Pricing</a></li>
                <li><a href="#" className="hover:text-white">Templates</a></li>
                <li><a href="#" className="hover:text-white">API</a></li>
              </ul>
            </div>
            <div>
              <h4 className="text-white font-semibold mb-4">Resources</h4>
              <ul className="space-y-2 text-sm">
                <li><a href="#" className="hover:text-white">Grant Writing Guide</a></li>
                <li><a href="#" className="hover:text-white">Funder Database</a></li>
                <li><a href="#" className="hover:text-white">Success Stories</a></li>
                <li><a href="#" className="hover:text-white">Blog</a></li>
              </ul>
            </div>
            <div>
              <h4 className="text-white font-semibold mb-4">Company</h4>
              <ul className="space-y-2 text-sm">
                <li><a href="#" className="hover:text-white">About</a></li>
                <li><a href="#" className="hover:text-white">Contact</a></li>
                <li><a href="#" className="hover:text-white">Privacy</a></li>
                <li><a href="#" className="hover:text-white">Terms</a></li>
              </ul>
            </div>
          </div>
          <div className="border-t border-gray-800 mt-12 pt-8 text-sm text-center">
            <p>&copy; 2025 InstaGrants. Expert methodology powered by Dewlyn Nonprofit Services.</p>
          </div>
        </div>
      </footer>
    </div>
  );
}
