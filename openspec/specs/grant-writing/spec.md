# grant-writing Specification

## Purpose
TBD - created by archiving change add-grant-writing-platform. Update Purpose after archive.
## Requirements
### Requirement: Business Intake Questionnaire
The system SHALL provide a multi-step questionnaire wizard to capture organization information including legal name, EIN, address, mission statement, focus areas, geographic service area, and contact details.

#### Scenario: Complete organization intake
- **WHEN** a user completes all required fields in the intake questionnaire
- **THEN** the system creates a structured business profile and advances to document upload

#### Scenario: Save partial progress
- **WHEN** a user partially completes the questionnaire and navigates away
- **THEN** the system saves progress and allows resumption from the last completed step

### Requirement: Document Upload System
The system SHALL accept uploads of IRS 501(c)(3) determination letters, bylaws, articles of incorporation, annual reports, and board rosters in PDF, DOC, and image formats.

#### Scenario: Upload determination letter
- **WHEN** a user uploads a valid 501(c)(3) determination letter
- **THEN** the system extracts the EIN and tax-exempt status date via OCR/AI

#### Scenario: Reject invalid document
- **WHEN** a user uploads an unsupported file type
- **THEN** the system displays an error message with supported formats

### Requirement: Financials and Impact Data Collection
The system SHALL collect financial data (revenue, expenses, funding sources) and impact metrics (beneficiaries served, program outcomes) for the past 3 years.

#### Scenario: Enter financial history
- **WHEN** a user enters revenue and expense data for 3 years
- **THEN** the system calculates growth trends and financial health indicators

### Requirement: Business Profile Engine
The system SHALL generate a normalized, structured business profile from intake data and extract AI-generated keywords for grant matching.

#### Scenario: Generate business keywords
- **WHEN** a business profile is created
- **THEN** the system uses AI to extract mission, program, geographic, and population keywords

### Requirement: Federal Grant Search Integration
The system SHALL search Grants.gov and SAM.gov for federal grant opportunities matching the organization's profile.

#### Scenario: Search federal grants
- **WHEN** an organization profile is complete
- **THEN** the system queries federal portals and returns matching opportunities within 30 seconds

### Requirement: State and Local Grant Search
The system SHALL search state and local government grant databases based on the organization's geographic service area.

#### Scenario: Filter by state
- **WHEN** an organization operates in Georgia
- **THEN** the system searches Georgia state grant portals and returns relevant opportunities

### Requirement: Private Foundation Grant Search
The system SHALL search private foundation databases including Foundation Directory and corporate giving programs.

#### Scenario: Search private foundations
- **WHEN** an organization focuses on youth education
- **THEN** the system returns foundations with youth education as a funding priority

### Requirement: AI Match Scoring Engine
The system SHALL score each grant opportunity based on mission alignment, organizational capacity, geographic fit, and historical success probability.

#### Scenario: Calculate match score
- **WHEN** a grant opportunity is found
- **THEN** the system calculates a 0-100 match score with breakdown by factor

#### Scenario: Rank grant opportunities
- **WHEN** multiple grants are scored
- **THEN** the system displays grants in priority order with highest match scores first

### Requirement: Eligibility Filter
The system SHALL automatically filter grants based on 501(c)(3) status, geographic eligibility, focus area, funding amount range, and application deadlines.

#### Scenario: Filter ineligible grants
- **WHEN** a grant requires 5+ years operating history
- **THEN** organizations with less than 5 years are filtered out and shown reason for ineligibility

### Requirement: Grant Requirement Checklist Generator
The system SHALL auto-generate a checklist of requirements for each selected grant opportunity based on the grant listing.

#### Scenario: Generate checklist
- **WHEN** a user selects a grant to pursue
- **THEN** the system creates a checklist with all required documents and information

### Requirement: AI Grant Proposal Generator (Dewlyn 8-Section Method)
The system SHALL generate draft grant proposals using AI based on the 8 standard sections: Abstract, Statement of Need, Organization History, Program Description, Goals & Objectives, Evaluation Plan, Budget, and Sustainability Plan.

#### Scenario: Generate full proposal draft
- **WHEN** a user requests a proposal draft for a matched grant
- **THEN** the system generates all 8 sections populated with organization data and grant requirements

#### Scenario: Edit individual section
- **WHEN** a user edits a generated section
- **THEN** the system saves changes and allows regeneration of that section only

### Requirement: Statement of Need with Research
The system SHALL generate Statement of Need sections with current statistics, research citations, and compelling narrative based on the organization's focus area.

#### Scenario: Include statistics
- **WHEN** generating a Statement of Need for homelessness
- **THEN** the system includes current homelessness statistics for the service area

### Requirement: Grant Writer Review Workflow
The system SHALL support submission of proposals for expert review by Dewlyn team members with feedback and revision tracking.

#### Scenario: Request expert review
- **WHEN** a user submits a proposal for review
- **THEN** the system notifies the Dewlyn review team and tracks status

#### Scenario: Provide feedback
- **WHEN** a reviewer provides feedback
- **THEN** the user receives notification and can view inline comments

### Requirement: Application Submission Tracking
The system SHALL track grant applications through status workflow: Draft → Submitted → Pending Review → Funded/Denied with deadline reminders.

#### Scenario: Track submission status
- **WHEN** a user marks a grant as submitted
- **THEN** the system updates status and schedules follow-up reminders

#### Scenario: Send deadline reminder
- **WHEN** a grant deadline is 7 days away
- **THEN** the system sends email and/or Slack notification to the user

### Requirement: Organization Dashboard
The system SHALL provide a dashboard showing grant pipeline, upcoming deadlines, success metrics, and recommended opportunities.

#### Scenario: View dashboard
- **WHEN** a user logs in
- **THEN** they see active grants, pending applications, and top 5 recommended opportunities

### Requirement: Grant Calendar View
The system SHALL display a calendar view of all grant deadlines, submission dates, and follow-up tasks.

#### Scenario: View monthly calendar
- **WHEN** a user opens the calendar view
- **THEN** they see all deadlines for the selected month with color-coded status

