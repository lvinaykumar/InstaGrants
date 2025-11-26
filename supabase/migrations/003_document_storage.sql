-- InstaGrants Document Storage Migration
-- ============================================================================
--
-- STORAGE STRATEGY:
--   - Files stored in Supabase Storage (blob storage)
--   - Metadata stored in PostgreSQL (documents table)
--   - Path format: {organization_id}/{document_type}/{filename}
--
-- STORAGE BUCKETS:
--   - org-documents: Organization documents (IRS letters, bylaws, etc.)
--   - proposal-attachments: Proposal supporting documents
--   - exports: Generated proposal exports (PDFs, DOCX)
--
-- ============================================================================

-- Update documents table to track storage location
ALTER TABLE documents
    ADD COLUMN IF NOT EXISTS storage_bucket VARCHAR(100),
    ADD COLUMN IF NOT EXISTS storage_path VARCHAR(500),
    ADD COLUMN IF NOT EXISTS public_url VARCHAR(1000),
    ADD COLUMN IF NOT EXISTS is_public BOOLEAN DEFAULT FALSE,
    ADD COLUMN IF NOT EXISTS version INTEGER DEFAULT 1,
    ADD COLUMN IF NOT EXISTS checksum VARCHAR(64);  -- SHA-256 hash for integrity

-- Add index for storage path lookups
CREATE INDEX IF NOT EXISTS idx_documents_storage_path ON documents(storage_bucket, storage_path);

-- ============================================================================
-- PROPOSAL ATTACHMENTS (Separate from org documents)
-- ============================================================================
CREATE TABLE IF NOT EXISTS proposal_attachments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    proposal_id UUID NOT NULL REFERENCES proposals(id) ON DELETE CASCADE,
    uploaded_by UUID REFERENCES users(id) ON DELETE SET NULL,
    attachment_type VARCHAR(50) NOT NULL,  -- budget_detail, support_letter, resume, other
    file_name VARCHAR(255) NOT NULL,
    storage_bucket VARCHAR(100) NOT NULL DEFAULT 'proposal-attachments',
    storage_path VARCHAR(500) NOT NULL,
    file_size INTEGER,
    mime_type VARCHAR(100),
    description TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_proposal_attachments_proposal ON proposal_attachments(proposal_id);

-- ============================================================================
-- EXPORTED DOCUMENTS (Generated PDFs, DOCX files)
-- ============================================================================
CREATE TABLE IF NOT EXISTS document_exports (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    proposal_id UUID REFERENCES proposals(id) ON DELETE CASCADE,
    organization_id UUID REFERENCES organizations(id) ON DELETE CASCADE,
    export_type VARCHAR(20) NOT NULL,  -- pdf, docx
    generated_by UUID REFERENCES users(id) ON DELETE SET NULL,
    storage_bucket VARCHAR(100) NOT NULL DEFAULT 'exports',
    storage_path VARCHAR(500) NOT NULL,
    file_size INTEGER,
    expires_at TIMESTAMP WITH TIME ZONE,  -- Auto-delete old exports
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_document_exports_proposal ON document_exports(proposal_id);
CREATE INDEX idx_document_exports_expires ON document_exports(expires_at);

-- ============================================================================
-- STORAGE POLICIES (To be created in Supabase Dashboard)
-- ============================================================================
-- Note: Run these in Supabase Dashboard > Storage > Policies
--
-- CREATE POLICY "Organization members can upload to their org folder"
-- ON storage.objects FOR INSERT
-- WITH CHECK (
--     bucket_id = 'org-documents'
--     AND (storage.foldername(name))[1] IN (
--         SELECT organization_id::text FROM user_organization_roles
--         WHERE user_id = auth.uid() AND status = 'active'
--     )
-- );
--
-- CREATE POLICY "Organization members can view their org files"
-- ON storage.objects FOR SELECT
-- USING (
--     bucket_id = 'org-documents'
--     AND (storage.foldername(name))[1] IN (
--         SELECT organization_id::text FROM user_organization_roles
--         WHERE user_id = auth.uid() AND status = 'active'
--     )
-- );

-- ============================================================================
-- DOCUMENT TYPE ENUM (For validation)
-- ============================================================================
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'document_type_enum') THEN
        CREATE TYPE document_type_enum AS ENUM (
            'irs_determination',    -- 501(c)(3) letter
            'bylaws',               -- Organization bylaws
            'articles_of_incorporation',
            'annual_report',
            'financial_audit',
            'financial_statements',
            'board_roster',
            'organizational_chart',
            'strategic_plan',
            'program_description',
            'logic_model',
            'evaluation_report',
            'support_letter',
            'mou',                  -- Memorandum of Understanding
            'partnership_agreement',
            'other'
        );
    END IF;
END $$;

-- ============================================================================
-- RLS POLICIES
-- ============================================================================
ALTER TABLE proposal_attachments ENABLE ROW LEVEL SECURITY;
ALTER TABLE document_exports ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view attachments for accessible proposals" ON proposal_attachments
    FOR SELECT USING (
        proposal_id IN (
            SELECT p.id FROM proposals p
            WHERE p.organization_id IN (
                SELECT organization_id FROM user_organization_roles
                WHERE user_id = auth.uid() AND status = 'active'
            )
        )
    );

CREATE POLICY "Users can add attachments to their org proposals" ON proposal_attachments
    FOR INSERT WITH CHECK (
        proposal_id IN (
            SELECT p.id FROM proposals p
            WHERE p.organization_id IN (
                SELECT uor.organization_id FROM user_organization_roles uor
                JOIN roles r ON r.id = uor.role_id
                WHERE uor.user_id = auth.uid()
                AND uor.status = 'active'
                AND r.permissions @> '["documents:write"]'::jsonb
            )
        )
    );

CREATE POLICY "Users can view their org exports" ON document_exports
    FOR SELECT USING (
        organization_id IN (
            SELECT organization_id FROM user_organization_roles
            WHERE user_id = auth.uid() AND status = 'active'
        )
    );
