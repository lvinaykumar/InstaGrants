import { Header, Footer } from '@/components/layout';

export default function PrivacyPage() {
  return (
    <div className="min-h-screen bg-gray-50">
      <Header />

      <section className="py-16">
        <div className="max-w-3xl mx-auto px-4">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Privacy Policy</h1>
          <p className="text-gray-500 mb-8">Last updated: January 2025</p>

          <div className="prose prose-gray max-w-none">
            <div className="bg-white rounded-xl shadow-sm p-8 space-y-6">
              <section>
                <h2 className="text-xl font-semibold text-gray-900 mb-3">1. Information We Collect</h2>
                <p className="text-gray-600">We collect information you provide directly, including:</p>
                <ul className="list-disc list-inside text-gray-600 mt-2 space-y-1">
                  <li>Organization name and contact information</li>
                  <li>Account credentials (email, password)</li>
                  <li>Organization documents (501(c)(3) letters, financials)</li>
                  <li>Grant proposal content</li>
                  <li>Usage data and analytics</li>
                </ul>
              </section>

              <section>
                <h2 className="text-xl font-semibold text-gray-900 mb-3">2. How We Use Your Information</h2>
                <p className="text-gray-600">We use your information to:</p>
                <ul className="list-disc list-inside text-gray-600 mt-2 space-y-1">
                  <li>Provide and improve our services</li>
                  <li>Generate grant proposals using AI</li>
                  <li>Match you with relevant funders</li>
                  <li>Communicate with you about your account</li>
                  <li>Send service updates and marketing (with consent)</li>
                </ul>
              </section>

              <section>
                <h2 className="text-xl font-semibold text-gray-900 mb-3">3. Data Security</h2>
                <p className="text-gray-600">
                  We implement industry-standard security measures to protect your data, including encryption
                  in transit and at rest. Your documents are stored securely and access is restricted to
                  authorized personnel only.
                </p>
              </section>

              <section>
                <h2 className="text-xl font-semibold text-gray-900 mb-3">4. Third-Party Services</h2>
                <p className="text-gray-600">We use the following third-party services:</p>
                <ul className="list-disc list-inside text-gray-600 mt-2 space-y-1">
                  <li>OpenAI - for AI-powered content generation</li>
                  <li>Supabase - for data storage and authentication</li>
                  <li>Stripe - for payment processing</li>
                </ul>
              </section>

              <section>
                <h2 className="text-xl font-semibold text-gray-900 mb-3">5. Your Rights</h2>
                <p className="text-gray-600">You have the right to:</p>
                <ul className="list-disc list-inside text-gray-600 mt-2 space-y-1">
                  <li>Access your personal data</li>
                  <li>Request correction of inaccurate data</li>
                  <li>Request deletion of your data</li>
                  <li>Export your data</li>
                  <li>Opt-out of marketing communications</li>
                </ul>
              </section>

              <section>
                <h2 className="text-xl font-semibold text-gray-900 mb-3">6. Contact Us</h2>
                <p className="text-gray-600">
                  For privacy-related inquiries, contact us at:{' '}
                  <a href="mailto:privacy@instagrants.com" className="text-primary-600 hover:underline">
                    privacy@instagrants.com
                  </a>
                </p>
              </section>
            </div>
          </div>
        </div>
      </section>

      <Footer minimal />
    </div>
  );
}
