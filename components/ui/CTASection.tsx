import Link from 'next/link';

interface CTASectionProps {
  title: string;
  subtitle: string;
  buttonText: string;
  buttonHref: string;
}

export default function CTASection({ title, subtitle, buttonText, buttonHref }: CTASectionProps) {
  return (
    <section className="py-16 bg-gradient-to-br from-primary-600 to-primary-800 text-white">
      <div className="max-w-4xl mx-auto text-center px-4">
        <h2 className="text-3xl font-bold mb-4">{title}</h2>
        <p className="text-xl text-primary-100 mb-8">{subtitle}</p>
        <Link
          href={buttonHref}
          className="inline-block bg-white text-primary-700 px-8 py-3 rounded-lg font-semibold hover:bg-primary-50 transition-colors"
        >
          {buttonText}
        </Link>
      </div>
    </section>
  );
}
