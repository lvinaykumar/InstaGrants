const sections = [
  { num: 1, title: 'Abstract', desc: 'Executive summary of your proposal' },
  { num: 2, title: 'Statement of Need', desc: 'Research-backed problem definition' },
  { num: 3, title: 'Organization History', desc: 'Your track record and credibility' },
  { num: 4, title: 'Program Description', desc: 'Methodology and target population' },
  { num: 5, title: 'Goals & Objectives', desc: 'Measurable outcomes and metrics' },
  { num: 6, title: 'Evaluation Plan', desc: 'How you will measure success' },
  { num: 7, title: 'Budget', desc: 'Detailed financial breakdown' },
  { num: 8, title: 'Sustainability', desc: 'Long-term funding strategy' },
];

export default function MethodologySection() {
  return (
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
          {sections.map((section) => (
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
  );
}
