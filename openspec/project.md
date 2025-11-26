# Project Context

## Purpose
InstaGrants is an AI-powered grant writing automation platform that helps small to mid-sized nonprofits find, match, and apply for grants. The platform uses the proven 8-section methodology from Dewlyn Nonprofit Services (Cheryl Smith, MPA) who has helped 3,000+ organizations secure millions in funding.

## Tech Stack
- **Frontend**: Next.js 16, React 19, TypeScript
- **Styling**: Tailwind CSS 4
- **State Management**: Zustand
- **Database**: Supabase (PostgreSQL)
- **Authentication**: NextAuth.js / Supabase Auth
- **AI**: OpenAI GPT-4o
- **File Storage**: Supabase Storage
- **Deployment**: Railway
- **Charts**: Chart.js

## Project Conventions

### Code Style
- TypeScript strict mode enabled
- Functional components with hooks
- Server Components by default, 'use client' only when needed
- ESLint + Next.js config

### Architecture Patterns
- App Router (Next.js 14+)
- Server Actions for mutations
- API Routes for external integrations
- Row Level Security (RLS) for multi-tenant data

### File Organization
```
app/                    # Next.js App Router pages
components/             # React components
  ├── ui/              # Reusable UI components
  ├── forms/           # Form components
  └── layouts/         # Layout components
lib/                    # Utilities and helpers
  ├── ai/              # OpenAI integration
  ├── db/              # Database queries
  └── grants/          # Grant search integrations
data/                   # File-based data storage
  ├── customers/       # Customer organizations
  ├── templates/       # Proposal templates
  └── grants/          # Grant opportunity data
openspec/              # Specifications and changes
docs/                   # Documentation
  └── requirements/    # Business requirements
```

### Testing Strategy
- Unit tests for utilities (Vitest)
- Integration tests for API routes
- E2E tests for critical flows (Playwright)

### Git Workflow
- `master` - production branch
- Feature branches: `feature/{description}`
- Bug fixes: `fix/{description}`
- Commit messages: conventional commits

## Domain Context

### Grant Writing Process (Dewlyn 8-Section Method)
1. **Abstract** - Executive summary of the proposal
2. **Statement of Need** - Research-backed problem definition
3. **Organization History** - Track record and credibility
4. **Program Description** - Methodology and target population
5. **Goals & Objectives** - SMART measurable outcomes
6. **Evaluation Plan** - How success is measured
7. **Budget** - Detailed financial breakdown
8. **Sustainability Plan** - Long-term funding strategy

### Grant Sources
- **Federal**: Grants.gov, SAM.gov
- **State/Local**: State-specific portals
- **Private**: Foundations, corporate giving

### Key Terminology
- **501(c)(3)**: Tax-exempt nonprofit status
- **EIN**: Employer Identification Number
- **LOI**: Letter of Inquiry
- **MOU**: Memorandum of Understanding
- **RFP**: Request for Proposal

## Important Constraints
- All proposals require human review before submission
- Must handle PII/sensitive data securely (EIN, financials)
- OpenAI API has rate limits and costs
- Some grant databases require paid subscriptions

## External Dependencies
- **OpenAI API**: AI content generation
- **Grants.gov API**: Federal grant search
- **Supabase**: Database, auth, storage
- **Slack API**: Notifications
- **Firecrawl**: Web scraping for funder research
