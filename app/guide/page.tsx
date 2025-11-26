import { Header, Footer } from '@/components/layout';
import { PageHeader, CTASection } from '@/components/ui';

const sections = [
  {
    num: 1,
    title: 'Abstract / Executive Summary',
    content: 'Your abstract is the first thing funders read. It should be a compelling 1-paragraph summary of your entire proposal: the problem, your solution, expected outcomes, and funding request.',
    tips: ['Keep it under 250 words', 'Write it last', 'Include your ask amount'],
  },
  {
    num: 2,
    title: 'Statement of Need',
    content: 'Demonstrate the problem your program addresses with research, statistics, and local data. Show why this problem matters and why it matters now.',
    tips: ['Use current statistics (within 3 years)', 'Include local data', 'Connect to funder priorities'],
  },
  {
    num: 3,
    title: 'Organization History',
    content: 'Establish your credibility by describing your organization\'s track record, mission, and qualifications to address this need.',
    tips: ['Highlight relevant experience', 'Include impact numbers', 'Mention previous grants'],
  },
  {
    num: 4,
    title: 'Program Description',
    content: 'Detail what you will do, how you will do it, who you will serve, and when activities will occur.',
    tips: ['Be specific about activities', 'Define target population clearly', 'Include a timeline'],
  },
  {
    num: 5,
    title: 'Goals & Objectives',
    content: 'Define SMART objectives: Specific, Measurable, Achievable, Relevant, and Time-bound.',
    tips: ['Limit to 2-3 goals', 'Make objectives measurable', 'Align with funder goals'],
  },
  {
    num: 6,
    title: 'Evaluation Plan',
    content: 'Explain how you will measure success and track progress toward your objectives.',
    tips: ['Define metrics clearly', 'Identify data sources', 'Include both process and outcome evaluation'],
  },
  {
    num: 7,
    title: 'Budget',
    content: 'Provide a detailed, realistic budget with line items and a narrative explaining each cost.',
    tips: ['Be realistic, not minimal', 'Include indirect costs', 'Show matching funds if available'],
  },
  {
    num: 8,
    title: 'Sustainability Plan',
    content: 'Describe how the program will continue after the grant period ends.',
    tips: ['Identify future funding sources', 'Show path to self-sufficiency', 'Demonstrate long-term thinking'],
  },
];

export default function GuidePage() {
  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      <PageHeader
        title="Grant Writing Guide"
        subtitle="Master the 8 essential sections of a winning grant proposal"
      />

      <section className="py-16">
        <div className="max-w-4xl mx-auto px-4">
          <div className="space-y-12">
            {sections.map((section) => (
              <div key={section.num} className="bg-white rounded-xl shadow-sm p-8">
                <div className="flex items-start gap-4">
                  <div className="w-12 h-12 bg-primary-100 rounded-full flex items-center justify-center flex-shrink-0">
                    <span className="text-xl font-bold text-primary-600">{section.num}</span>
                  </div>
                  <div className="flex-1">
                    <h2 className="text-xl font-bold text-gray-900 mb-3">{section.title}</h2>
                    <p className="text-gray-600 mb-4">{section.content}</p>
                    <div className="bg-gray-50 rounded-lg p-4">
                      <h4 className="text-sm font-semibold text-gray-700 mb-2">Pro Tips:</h4>
                      <ul className="space-y-1">
                        {section.tips.map((tip, i) => (
                          <li key={i} className="text-sm text-gray-600 flex items-center gap-2">
                            <span className="text-primary-500">•</span> {tip}
                          </li>
                        ))}
                      </ul>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="py-16 bg-white">
        <div className="max-w-4xl mx-auto px-4 text-center">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">Common Reasons Grants Get Denied</h2>
          <div className="grid md:grid-cols-2 gap-4 text-left mt-8">
            <div className="p-4 bg-red-50 rounded-lg">
              <p className="text-sm text-gray-700">❌ Not following funder guidelines</p>
            </div>
            <div className="p-4 bg-red-50 rounded-lg">
              <p className="text-sm text-gray-700">❌ Weak statement of need</p>
            </div>
            <div className="p-4 bg-red-50 rounded-lg">
              <p className="text-sm text-gray-700">❌ Unrealistic budget</p>
            </div>
            <div className="p-4 bg-red-50 rounded-lg">
              <p className="text-sm text-gray-700">❌ Missing required documents</p>
            </div>
            <div className="p-4 bg-red-50 rounded-lg">
              <p className="text-sm text-gray-700">❌ Vague or unmeasurable objectives</p>
            </div>
            <div className="p-4 bg-red-50 rounded-lg">
              <p className="text-sm text-gray-700">❌ No sustainability plan</p>
            </div>
          </div>
        </div>
      </section>

      <CTASection
        title="Let AI Help You Write Better Grants"
        subtitle="InstaGrants generates all 8 sections using proven methodology"
        buttonText="Try It Free"
        buttonHref="/signup"
      />
      <Footer />
    </div>
  );
}
