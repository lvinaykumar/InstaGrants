import { Header, Footer } from '@/components/layout';
import { PageHeader, CTASection } from '@/components/ui';

export default function AboutPage() {
  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      <PageHeader
        title="About InstaGrants"
        subtitle="Empowering nonprofits to win more grants through AI and expert methodology"
      />

      {/* Mission Section */}
      <section className="py-16">
        <div className="max-w-4xl mx-auto px-4">
          <h2 className="text-2xl font-bold text-gray-900 mb-6">Our Mission</h2>
          <p className="text-lg text-gray-600 mb-6">
            InstaGrants was founded to democratize access to professional grant writing.
            We believe every nonprofit, regardless of size or budget, deserves the tools
            and expertise to secure funding for their mission.
          </p>
          <p className="text-lg text-gray-600">
            By combining AI technology with proven grant writing methodology from
            Dewlyn Nonprofit Services, we help organizations create compelling proposals
            that get funded.
          </p>
        </div>
      </section>

      {/* Expert Section */}
      <section className="py-16 bg-white">
        <div className="max-w-4xl mx-auto px-4">
          <h2 className="text-2xl font-bold text-gray-900 mb-6">Expert Methodology</h2>
          <div className="bg-primary-50 rounded-xl p-8">
            <h3 className="text-xl font-semibold text-gray-900 mb-4">Powered by Dewlyn Nonprofit Services</h3>
            <p className="text-gray-600 mb-4">
              Our platform is built on the expertise of Cheryl Smith, MPA - CEO of Dewlyn
              Nonprofit Services with over 25 years of nonprofit experience. As a member
              of the American Grant Writers&apos; Association, Cheryl has helped 3,000+
              nonprofit leaders secure millions in funding.
            </p>
            <ul className="space-y-2 text-gray-600">
              <li className="flex items-center gap-2">
                <span className="text-primary-600">✓</span> 25+ years nonprofit expertise
              </li>
              <li className="flex items-center gap-2">
                <span className="text-primary-600">✓</span> 3,000+ organizations served annually
              </li>
              <li className="flex items-center gap-2">
                <span className="text-primary-600">✓</span> Millions in grants secured
              </li>
              <li className="flex items-center gap-2">
                <span className="text-primary-600">✓</span> Author of &quot;21 Ways to Fund a Nonprofit&quot;
              </li>
            </ul>
          </div>
        </div>
      </section>

      {/* Values Section */}
      <section className="py-16">
        <div className="max-w-4xl mx-auto px-4">
          <h2 className="text-2xl font-bold text-gray-900 mb-8">Our Values</h2>
          <div className="grid md:grid-cols-3 gap-6">
            <div className="text-center">
              <div className="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <span className="text-2xl">🎯</span>
              </div>
              <h3 className="font-semibold text-gray-900 mb-2">Mission-Driven</h3>
              <p className="text-sm text-gray-600">We exist to help nonprofits succeed in their missions</p>
            </div>
            <div className="text-center">
              <div className="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <span className="text-2xl">🤝</span>
              </div>
              <h3 className="font-semibold text-gray-900 mb-2">Accessible</h3>
              <p className="text-sm text-gray-600">Professional tools for organizations of all sizes</p>
            </div>
            <div className="text-center">
              <div className="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <span className="text-2xl">✨</span>
              </div>
              <h3 className="font-semibold text-gray-900 mb-2">Quality</h3>
              <p className="text-sm text-gray-600">Expert-backed methodology with human oversight</p>
            </div>
          </div>
        </div>
      </section>

      <CTASection
        title="Ready to Transform Your Grant Writing?"
        subtitle="Join thousands of nonprofits winning more grants"
        buttonText="Start Free Trial"
        buttonHref="/signup"
      />
      <Footer />
    </div>
  );
}
