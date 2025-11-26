const faqs = [
  {
    question: "What's included in the free trial?",
    answer: "All features of your selected plan are available during the 14-day trial. No credit card required to start.",
  },
  {
    question: "Can I change plans later?",
    answer: "Yes! You can upgrade or downgrade your plan at any time. Changes take effect on your next billing cycle.",
  },
  {
    question: 'What is an "expert review"?',
    answer: "Expert reviews are conducted by our team of professional grant writers with 25+ years of experience. They review your AI-generated proposals and provide feedback to improve your chances of funding.",
  },
  {
    question: "Do you offer nonprofit discounts?",
    answer: "Yes! We offer a 20% discount for registered 501(c)(3) organizations. Contact us with your EIN to get the discount applied.",
  },
  {
    question: "What payment methods do you accept?",
    answer: "We accept all major credit cards, ACH bank transfers, and can invoice for annual Enterprise plans.",
  },
];

export default function PricingFAQ() {
  return (
    <section className="py-16 bg-white">
      <div className="max-w-3xl mx-auto px-4">
        <h2 className="text-2xl font-bold text-gray-900 text-center mb-12">
          Frequently Asked Questions
        </h2>
        <div className="space-y-6">
          {faqs.map((faq, index) => (
            <div key={index} className="border-b border-gray-200 pb-6">
              <h3 className="text-lg font-semibold text-gray-900 mb-2">{faq.question}</h3>
              <p className="text-gray-600">{faq.answer}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
