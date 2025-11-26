import { Header, Footer } from '@/components/layout';
import { PageHeader } from '@/components/ui';
import ContactForm from './ContactForm';

export default function ContactPage() {
  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      <PageHeader
        title="Contact Us"
        subtitle="Have questions? We'd love to hear from you."
      />

      <section className="py-16">
        <div className="max-w-5xl mx-auto px-4">
          <div className="grid md:grid-cols-2 gap-12">
            {/* Contact Info */}
            <div>
              <h2 className="text-xl font-bold text-gray-900 mb-6">Get in Touch</h2>
              <div className="space-y-6">
                <div>
                  <h3 className="font-semibold text-gray-900 mb-2">Email</h3>
                  <p className="text-gray-600">support@instagrants.com</p>
                </div>
                <div>
                  <h3 className="font-semibold text-gray-900 mb-2">Sales Inquiries</h3>
                  <p className="text-gray-600">sales@instagrants.com</p>
                </div>
                <div>
                  <h3 className="font-semibold text-gray-900 mb-2">Office Hours</h3>
                  <p className="text-gray-600">Monday - Friday: 9am - 5pm EST</p>
                </div>
              </div>

              <div className="mt-8 p-6 bg-primary-50 rounded-xl">
                <h3 className="font-semibold text-gray-900 mb-2">Need Expert Help?</h3>
                <p className="text-sm text-gray-600 mb-4">
                  For hands-on grant writing support, connect with Dewlyn Nonprofit Services.
                </p>
                <a
                  href="https://dewlyn.com"
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-primary-600 hover:underline text-sm font-medium"
                >
                  Visit Dewlyn.com →
                </a>
              </div>
            </div>

            {/* Contact Form */}
            <ContactForm />
          </div>
        </div>
      </section>

      <Footer />
    </div>
  );
}
