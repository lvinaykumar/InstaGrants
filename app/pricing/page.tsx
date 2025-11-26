import { Header, Footer } from '@/components/layout';
import { PageHeader, CTASection } from '@/components/ui';
import PricingCards from './PricingCards';
import PricingFAQ from './PricingFAQ';

export default function PricingPage() {
  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      <PageHeader
        title="Simple, Transparent Pricing"
        subtitle="Choose the plan that fits your organization. All plans include a 14-day free trial."
      />
      <PricingCards />
      <PricingFAQ />
      <CTASection
        title="Ready to Win More Grants?"
        subtitle="Start your free trial today. No credit card required."
        buttonText="Start Free Trial"
        buttonHref="/signup"
      />
      <Footer minimal />
    </div>
  );
}
