const features = [
  {
    title: 'Grant Readiness Assessment',
    description: "Evaluate your organization's readiness with our 12-action checklist to position for funding in 90 days.",
    icon: 'check',
    color: 'primary',
  },
  {
    title: 'AI Proposal Generator',
    description: 'Generate all 8 standard sections of a grant proposal with AI assistance based on expert methodology.',
    icon: 'edit',
    color: 'secondary',
  },
  {
    title: 'Funder Matching',
    description: 'Find the right funders for your mission across government, private foundations, and corporate sources.',
    icon: 'search',
    color: 'amber',
  },
  {
    title: 'Statement of Need Builder',
    description: 'Create research-backed need statements with current statistics and compelling narratives.',
    icon: 'chart',
    color: 'violet',
  },
  {
    title: 'Grant Calendar',
    description: 'Track deadlines, submission status, and follow-ups with our integrated grant management calendar.',
    icon: 'calendar',
    color: 'cyan',
  },
  {
    title: 'Expert Review',
    description: 'Get your proposals reviewed by grant writing experts with 25+ years of experience winning grants.',
    icon: 'users',
    color: 'pink',
  },
];

const icons: Record<string, React.ReactNode> = {
  check: <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />,
  edit: <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />,
  search: <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />,
  chart: <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />,
  calendar: <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" />,
  users: <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z" />,
};

const colorClasses: Record<string, { bg: string; text: string }> = {
  primary: { bg: 'bg-primary-100', text: 'text-primary-600' },
  secondary: { bg: 'bg-secondary-100', text: 'text-secondary-600' },
  amber: { bg: 'bg-amber-100', text: 'text-amber-600' },
  violet: { bg: 'bg-violet-100', text: 'text-violet-600' },
  cyan: { bg: 'bg-cyan-100', text: 'text-cyan-600' },
  pink: { bg: 'bg-pink-100', text: 'text-pink-600' },
};

export default function FeaturesSection() {
  return (
    <section id="features" className="py-20">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-16">
          <h2 className="text-3xl font-bold text-gray-900 mb-4">
            Everything You Need to Write Winning Grants
          </h2>
          <p className="text-lg text-gray-600 max-w-2xl mx-auto">
            From readiness assessment to proposal submission, we guide you through every step
          </p>
        </div>

        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
          {features.map((feature) => (
            <div key={feature.title} className="grant-card">
              <div className={`w-12 h-12 ${colorClasses[feature.color].bg} rounded-lg flex items-center justify-center mb-4`}>
                <svg className={`w-6 h-6 ${colorClasses[feature.color].text}`} fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  {icons[feature.icon]}
                </svg>
              </div>
              <h3 className="text-lg font-semibold text-gray-900 mb-2">{feature.title}</h3>
              <p className="text-gray-600">{feature.description}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
