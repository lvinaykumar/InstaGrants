import { Header, Footer } from '@/components/layout';
import HeroSection from './HeroSection';
import StatsSection from './StatsSection';
import FeaturesSection from './FeaturesSection';
import MethodologySection from './MethodologySection';
import { CTASection } from '@/components/ui';

export default function Home() {
  return (
    <div className="min-h-screen">
      <Header />
      <HeroSection />
      <StatsSection />
      <FeaturesSection />
      <MethodologySection />
      <CTASection
        title="Ready to Win More Grants?"
        subtitle="Join thousands of nonprofit leaders who have secured millions in funding"
        buttonText="Start Free Trial"
        buttonHref="/signup"
      />
      <Footer />
    </div>
  );
}
