# Change: Add Grant Writing Platform Core Features

## Why
Small to mid-sized nonprofits struggle with grant writing due to lack of expertise, time, and resources. InstaGrants automates the end-to-end grant writing process - from intake and profile building through grant matching, scoring, and application submission - using AI powered by Dewlyn Nonprofit Services' proven methodology.

## What Changes

### Phase 0: Marketing Website (COMPLETED)
- **Project Foundation** - Next.js 16, React 19, Tailwind CSS 4, TypeScript
- **Deployment** - Railway hosting at instagrants-production-0fa5.up.railway.app
- **Landing Page** - Hero, stats, features, methodology, CTA sections
- **Public Pages** - Pricing, About, Contact, Guide, Privacy, Terms
- **Auth Pages** - Sign Up, Login (UI only, not functional yet)
- **User Pages** - Dashboard, Templates (UI shells, not functional yet)
- **Component Library** - Reusable Header, Footer, PageHeader, CTASection
- **Data Structure** - /data/ folder for customers, templates, grants

### Phase 1: Intake Layer
- **Business Questionnaire** - Guided intake form for organization details
- **Document Uploads** - Support for IRS determination letters, bylaws, financials
- **Financials & Impact Data** - Revenue, expenses, beneficiary metrics, outcomes

### Phase 2: Business Profile Engine
- **Structured Business Profile** - Normalized organization data model
- **Data Normalization** - Standardize inputs for matching
- **Business Keywords Generator** - AI-extracted keywords for grant matching

### Phase 3: Grant Search Layer
- **Federal Grant Portal Search** - Grants.gov, SAM.gov integration
- **State & Local Grant Search** - State-specific grant databases
- **Private Foundation Search** - Foundation Directory, corporate grants

### Phase 4: Matching & Scoring
- **Grant Dataset Aggregation** - Unified view of all opportunities
- **Eligibility Filter** - Auto-filter by 501(c)(3) status, geography, focus area
- **AI Match Scoring Engine** - Score grants by fit (mission, capacity, history)
- **Grant Priority Ranking** - Ranked list with success probability

### Phase 5: Output & Writing
- **Grant Requirement Checklist** - Auto-generated per-grant requirements
- **Draft Grant Package** - AI-generated 8-section proposal (Dewlyn methodology)
- **Grant Writer Review** - Expert review workflow with Dewlyn team
- **Application Submission** - Tracking and submission management

## Impact
- Affected specs: `intake`, `profile-engine`, `grant-search`, `matching`, `proposal-generator`
- Affected code: Full-stack implementation - pages, components, API routes, database
- New integrations: OpenAI API, Grants.gov API, Foundation databases
- Database: PostgreSQL/Supabase for organizations, grants, proposals, matches
