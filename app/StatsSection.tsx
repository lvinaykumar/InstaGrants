const stats = [
  { value: '3,000+', label: 'Nonprofits Served Annually' },
  { value: '$10M+', label: 'Grants Secured' },
  { value: '25+', label: 'Years of Expertise' },
  { value: '8', label: 'Proposal Sections Covered' },
];

export default function StatsSection() {
  return (
    <section className="py-12 bg-white border-b border-gray-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-8">
          {stats.map((stat) => (
            <div key={stat.label} className="text-center">
              <div className="text-4xl font-bold text-primary-600">{stat.value}</div>
              <div className="text-sm text-gray-600 mt-1">{stat.label}</div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
