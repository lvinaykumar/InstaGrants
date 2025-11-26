import { Header, Footer } from '@/components/layout';
import { PageHeader, CTASection } from '@/components/ui';
import Link from 'next/link';

const templates = [
  { name: 'Youth Education', count: 3, icon: '📚' },
  { name: 'Homelessness', count: 2, icon: '🏠' },
  { name: 'Healthcare', count: 3, icon: '🏥' },
  { name: 'Arts & Culture', count: 2, icon: '🎨' },
  { name: 'Environment', count: 2, icon: '🌱' },
  { name: 'Veterans', count: 2, icon: '🎖️' },
  { name: 'Animal Welfare', count: 2, icon: '🐾' },
  { name: 'Food Security', count: 2, icon: '🍎' },
  { name: 'Mental Health', count: 2, icon: '🧠' },
  { name: 'Senior Services', count: 2, icon: '👴' },
  { name: 'Workforce Development', count: 2, icon: '💼' },
  { name: 'Community Development', count: 2, icon: '🏘️' },
];

export default function TemplatesPage() {
  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      <PageHeader
        title="Grant Proposal Templates"
        subtitle="Pre-written templates by nonprofit cause. Customize and submit faster."
      />

      <section className="py-16">
        <div className="max-w-6xl mx-auto px-4">
          <div className="grid md:grid-cols-3 lg:grid-cols-4 gap-6">
            {templates.map((template) => (
              <div
                key={template.name}
                className="bg-white rounded-xl shadow-sm p-6 hover:shadow-lg transition-shadow cursor-pointer"
              >
                <div className="text-4xl mb-4">{template.icon}</div>
                <h3 className="font-semibold text-gray-900 mb-1">{template.name}</h3>
                <p className="text-sm text-gray-500">{template.count} templates</p>
              </div>
            ))}
          </div>

          <div className="mt-12 bg-primary-50 rounded-xl p-8 text-center">
            <h3 className="text-xl font-bold text-gray-900 mb-2">Don&apos;t see your cause?</h3>
            <p className="text-gray-600 mb-4">
              We&apos;re constantly adding new templates. Request one or use our AI to generate custom proposals.
            </p>
            <Link href="/contact" className="text-primary-600 hover:underline font-medium">
              Request a Template →
            </Link>
          </div>
        </div>
      </section>

      <section className="py-16 bg-white">
        <div className="max-w-4xl mx-auto px-4">
          <h2 className="text-2xl font-bold text-gray-900 mb-8 text-center">What&apos;s Included</h2>
          <div className="grid md:grid-cols-2 gap-6">
            <div className="p-6 bg-gray-50 rounded-xl">
              <h3 className="font-semibold text-gray-900 mb-2">Full Grant Proposal</h3>
              <p className="text-sm text-gray-600">All 8 sections pre-written for your cause</p>
            </div>
            <div className="p-6 bg-gray-50 rounded-xl">
              <h3 className="font-semibold text-gray-900 mb-2">Letter of Inquiry</h3>
              <p className="text-sm text-gray-600">Professional LOI template</p>
            </div>
            <div className="p-6 bg-gray-50 rounded-xl">
              <h3 className="font-semibold text-gray-900 mb-2">Budget Template</h3>
              <p className="text-sm text-gray-600">Standard grant budget with narrative</p>
            </div>
            <div className="p-6 bg-gray-50 rounded-xl">
              <h3 className="font-semibold text-gray-900 mb-2">Common Grant Application</h3>
              <p className="text-sm text-gray-600">Responses for standard questions</p>
            </div>
          </div>
        </div>
      </section>

      <CTASection
        title="Start Using Templates Today"
        subtitle="Sign up for free and access our full template library"
        buttonText="Get Started Free"
        buttonHref="/signup"
      />
      <Footer />
    </div>
  );
}
