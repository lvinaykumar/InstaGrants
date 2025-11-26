-- InstaGrants Database Schema
-- Initial migration: Core tables for grant writing platform

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================================================
-- ORGANIZATIONS (Nonprofits)
-- ============================================================================
CREATE TABLE organizations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    ein VARCHAR(20), -- Employer Identification Number
    mission TEXT,
    website VARCHAR(500),
    address_street VARCHAR(255),
    address_city VARCHAR(100),
    address_state VARCHAR(50),
    address_zip VARCHAR(20),
    address_country VARCHAR(100) DEFAULT 'USA',
    phone VARCHAR(50),
    founded_year INTEGER,
    organization_type VARCHAR(50), -- 501c3, 501c4, etc.
    focus_areas TEXT[], -- Array of focus areas
    geographic_scope VARCHAR(50), -- local, regional, national, international
    annual_budget DECIMAL(15, 2),
    staff_count INTEGER,
    volunteer_count INTEGER,
    beneficiaries_served INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================================================
-- USERS
-- ============================================================================
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(255),
    password_hash VARCHAR(255), -- For email/password auth
    avatar_url VARCHAR(500),
    role VARCHAR(50) DEFAULT 'user', -- user, admin, reviewer
    organization_id UUID REFERENCES organizations(id) ON DELETE SET NULL,
    email_verified BOOLEAN DEFAULT FALSE,
    last_login_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================================================
-- DOCUMENTS (Uploaded files)
-- ============================================================================
CREATE TABLE documents (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    uploaded_by UUID REFERENCES users(id) ON DELETE SET NULL,
    document_type VARCHAR(50) NOT NULL, -- irs_determination, bylaws, annual_report, financials, board_roster
    file_name VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    file_size INTEGER,
    mime_type VARCHAR(100),
    extracted_text TEXT, -- OCR or parsed text
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================================================
-- GRANTS (Funding opportunities)
-- ============================================================================
CREATE TABLE grants (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    source_type VARCHAR(50) NOT NULL, -- federal, state, private, corporate
    source_name VARCHAR(255) NOT NULL, -- Funder name
    title VARCHAR(500) NOT NULL,
    description TEXT,
    funding_amount_min DECIMAL(15, 2),
    funding_amount_max DECIMAL(15, 2),
    deadline DATE,
    eligibility_criteria TEXT,
    focus_areas TEXT[],
    geographic_restrictions TEXT[],
    application_url VARCHAR(500),
    external_id VARCHAR(100), -- ID from grants.gov, etc.
    status VARCHAR(50) DEFAULT 'open', -- open, closed, upcoming
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================================================
-- GRANT MATCHES (Organization <-> Grant matching)
-- ============================================================================
CREATE TABLE grant_matches (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    grant_id UUID NOT NULL REFERENCES grants(id) ON DELETE CASCADE,
    match_score DECIMAL(5, 2), -- 0-100 score
    mission_alignment_score DECIMAL(5, 2),
    capacity_score DECIMAL(5, 2),
    geographic_score DECIMAL(5, 2),
    match_reasons TEXT[],
    status VARCHAR(50) DEFAULT 'suggested', -- suggested, saved, applied, rejected
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(organization_id, grant_id)
);

-- ============================================================================
-- PROPOSALS (Grant applications)
-- ============================================================================
CREATE TABLE proposals (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    grant_id UUID REFERENCES grants(id) ON DELETE SET NULL,
    created_by UUID REFERENCES users(id) ON DELETE SET NULL,
    title VARCHAR(500) NOT NULL,
    status VARCHAR(50) DEFAULT 'draft', -- draft, in_review, submitted, funded, denied

    -- 8 Sections (Dewlyn methodology)
    section_abstract TEXT,
    section_statement_of_need TEXT,
    section_organization_history TEXT,
    section_program_description TEXT,
    section_goals_objectives TEXT,
    section_evaluation_plan TEXT,
    section_budget JSONB DEFAULT '{}',
    section_sustainability TEXT,

    -- Metadata
    requested_amount DECIMAL(15, 2),
    project_start_date DATE,
    project_end_date DATE,
    submitted_at TIMESTAMP WITH TIME ZONE,
    funded_amount DECIMAL(15, 2),
    reviewer_notes TEXT,

    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================================================
-- PROPOSAL VERSIONS (Track revisions)
-- ============================================================================
CREATE TABLE proposal_versions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    proposal_id UUID NOT NULL REFERENCES proposals(id) ON DELETE CASCADE,
    version_number INTEGER NOT NULL,
    content JSONB NOT NULL, -- Snapshot of all sections
    changed_by UUID REFERENCES users(id) ON DELETE SET NULL,
    change_summary TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================================================
-- AI GENERATIONS (Track AI-generated content)
-- ============================================================================
CREATE TABLE ai_generations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    proposal_id UUID REFERENCES proposals(id) ON DELETE CASCADE,
    organization_id UUID REFERENCES organizations(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    generation_type VARCHAR(50) NOT NULL, -- section, keywords, match_analysis
    section_name VARCHAR(50),
    prompt TEXT,
    response TEXT,
    model VARCHAR(100),
    tokens_used INTEGER,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================================================
-- INDEXES
-- ============================================================================
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_organization ON users(organization_id);
CREATE INDEX idx_documents_organization ON documents(organization_id);
CREATE INDEX idx_documents_type ON documents(document_type);
CREATE INDEX idx_grants_deadline ON grants(deadline);
CREATE INDEX idx_grants_source_type ON grants(source_type);
CREATE INDEX idx_grants_status ON grants(status);
CREATE INDEX idx_grant_matches_organization ON grant_matches(organization_id);
CREATE INDEX idx_grant_matches_score ON grant_matches(match_score DESC);
CREATE INDEX idx_proposals_organization ON proposals(organization_id);
CREATE INDEX idx_proposals_status ON proposals(status);
CREATE INDEX idx_proposals_grant ON proposals(grant_id);

-- ============================================================================
-- UPDATED_AT TRIGGER
-- ============================================================================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_organizations_updated_at BEFORE UPDATE ON organizations
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_grants_updated_at BEFORE UPDATE ON grants
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_grant_matches_updated_at BEFORE UPDATE ON grant_matches
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_proposals_updated_at BEFORE UPDATE ON proposals
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- ROW LEVEL SECURITY (RLS)
-- ============================================================================
ALTER TABLE organizations ENABLE ROW LEVEL SECURITY;
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE documents ENABLE ROW LEVEL SECURITY;
ALTER TABLE proposals ENABLE ROW LEVEL SECURITY;
ALTER TABLE grant_matches ENABLE ROW LEVEL SECURITY;

-- Users can read their own organization's data
CREATE POLICY "Users can view own organization" ON organizations
    FOR SELECT USING (
        id IN (SELECT organization_id FROM users WHERE id = auth.uid())
    );

CREATE POLICY "Users can update own organization" ON organizations
    FOR UPDATE USING (
        id IN (SELECT organization_id FROM users WHERE id = auth.uid())
    );

-- Users can manage their own profile
CREATE POLICY "Users can view own profile" ON users
    FOR SELECT USING (id = auth.uid());

CREATE POLICY "Users can update own profile" ON users
    FOR UPDATE USING (id = auth.uid());

-- Documents policy
CREATE POLICY "Users can view own org documents" ON documents
    FOR SELECT USING (
        organization_id IN (SELECT organization_id FROM users WHERE id = auth.uid())
    );

CREATE POLICY "Users can insert own org documents" ON documents
    FOR INSERT WITH CHECK (
        organization_id IN (SELECT organization_id FROM users WHERE id = auth.uid())
    );

-- Proposals policy
CREATE POLICY "Users can view own org proposals" ON proposals
    FOR SELECT USING (
        organization_id IN (SELECT organization_id FROM users WHERE id = auth.uid())
    );

CREATE POLICY "Users can manage own org proposals" ON proposals
    FOR ALL USING (
        organization_id IN (SELECT organization_id FROM users WHERE id = auth.uid())
    );

-- Grant matches policy
CREATE POLICY "Users can view own org matches" ON grant_matches
    FOR SELECT USING (
        organization_id IN (SELECT organization_id FROM users WHERE id = auth.uid())
    );

-- Grants are public read
ALTER TABLE grants ENABLE ROW LEVEL SECURITY;
CREATE POLICY "Grants are publicly readable" ON grants
    FOR SELECT USING (true);
