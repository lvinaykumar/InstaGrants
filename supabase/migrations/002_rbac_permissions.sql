-- InstaGrants RBAC (Role-Based Access Control) Migration
-- ============================================================================
--
-- ROLE HIERARCHY:
--
-- SYSTEM LEVEL:
--   - super_admin: Full system access, can manage all organizations
--
-- ORGANIZATION LEVEL:
--   - org_admin: Full access to their organization (first user auto-assigned)
--   - org_editor: Can create/edit proposals, grants, documents
--   - org_viewer: Read-only access to organization data
--
-- RULES:
--   - First user to create an organization becomes org_admin
--   - org_admin can invite users and assign roles within their org
--   - super_admin can access any organization
--   - Users can belong to multiple organizations with different roles
-- ============================================================================

-- ============================================================================
-- ROLES TABLE (System-wide role definitions)
-- ============================================================================
CREATE TABLE roles (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(50) UNIQUE NOT NULL,
    display_name VARCHAR(100) NOT NULL,
    description TEXT,
    level VARCHAR(20) NOT NULL CHECK (level IN ('system', 'organization')),
    permissions JSONB DEFAULT '[]',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Insert default roles
INSERT INTO roles (name, display_name, description, level, permissions) VALUES
    ('super_admin', 'Super Administrator', 'Full system access - can manage all organizations and users', 'system',
     '["*"]'::jsonb),

    ('org_admin', 'Organization Admin', 'Full access to organization - can manage members, settings, and all content', 'organization',
     '["org:read", "org:write", "org:delete", "org:settings", "members:read", "members:write", "members:delete", "proposals:read", "proposals:write", "proposals:delete", "proposals:submit", "grants:read", "grants:write", "documents:read", "documents:write", "documents:delete"]'::jsonb),

    ('org_editor', 'Organization Editor', 'Can create and edit proposals, manage documents', 'organization',
     '["org:read", "members:read", "proposals:read", "proposals:write", "grants:read", "documents:read", "documents:write"]'::jsonb),

    ('org_viewer', 'Organization Viewer', 'Read-only access to organization data', 'organization',
     '["org:read", "members:read", "proposals:read", "grants:read", "documents:read"]'::jsonb);

-- ============================================================================
-- USER_ORGANIZATION_ROLES (Many-to-many with roles)
-- ============================================================================
CREATE TABLE user_organization_roles (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    role_id UUID NOT NULL REFERENCES roles(id) ON DELETE RESTRICT,
    invited_by UUID REFERENCES users(id) ON DELETE SET NULL,
    invited_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    accepted_at TIMESTAMP WITH TIME ZONE,
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('pending', 'active', 'suspended', 'removed')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(user_id, organization_id)  -- One role per user per organization
);

-- ============================================================================
-- SYSTEM_ROLES (For super_admin assignments - not tied to org)
-- ============================================================================
CREATE TABLE user_system_roles (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    role_id UUID NOT NULL REFERENCES roles(id) ON DELETE RESTRICT,
    granted_by UUID REFERENCES users(id) ON DELETE SET NULL,
    granted_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(user_id, role_id)
);

-- ============================================================================
-- ORGANIZATION INVITATIONS
-- ============================================================================
CREATE TABLE organization_invitations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    email VARCHAR(255) NOT NULL,
    role_id UUID NOT NULL REFERENCES roles(id) ON DELETE RESTRICT,
    invited_by UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token VARCHAR(100) UNIQUE NOT NULL,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL,
    accepted_at TIMESTAMP WITH TIME ZONE,
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'accepted', 'expired', 'cancelled')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================================================
-- AUDIT LOG (Track permission changes)
-- ============================================================================
CREATE TABLE permission_audit_log (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    action VARCHAR(50) NOT NULL, -- role_assigned, role_removed, invitation_sent, etc.
    actor_id UUID REFERENCES users(id) ON DELETE SET NULL,
    target_user_id UUID REFERENCES users(id) ON DELETE SET NULL,
    organization_id UUID REFERENCES organizations(id) ON DELETE SET NULL,
    role_id UUID REFERENCES roles(id) ON DELETE SET NULL,
    details JSONB DEFAULT '{}',
    ip_address VARCHAR(45),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================================================
-- INDEXES
-- ============================================================================
CREATE INDEX idx_user_org_roles_user ON user_organization_roles(user_id);
CREATE INDEX idx_user_org_roles_org ON user_organization_roles(organization_id);
CREATE INDEX idx_user_org_roles_role ON user_organization_roles(role_id);
CREATE INDEX idx_user_org_roles_status ON user_organization_roles(status);
CREATE INDEX idx_user_system_roles_user ON user_system_roles(user_id);
CREATE INDEX idx_org_invitations_email ON organization_invitations(email);
CREATE INDEX idx_org_invitations_token ON organization_invitations(token);
CREATE INDEX idx_org_invitations_status ON organization_invitations(status);
CREATE INDEX idx_permission_audit_actor ON permission_audit_log(actor_id);
CREATE INDEX idx_permission_audit_target ON permission_audit_log(target_user_id);
CREATE INDEX idx_permission_audit_org ON permission_audit_log(organization_id);

-- ============================================================================
-- UPDATE TRIGGER
-- ============================================================================
CREATE TRIGGER update_user_org_roles_updated_at
    BEFORE UPDATE ON user_organization_roles
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- HELPER FUNCTIONS
-- ============================================================================

-- Function to check if user has permission in organization
CREATE OR REPLACE FUNCTION user_has_permission(
    p_user_id UUID,
    p_organization_id UUID,
    p_permission VARCHAR
) RETURNS BOOLEAN AS $$
DECLARE
    v_has_permission BOOLEAN := FALSE;
    v_permissions JSONB;
BEGIN
    -- Check system-level roles first (super_admin)
    SELECT r.permissions INTO v_permissions
    FROM user_system_roles usr
    JOIN roles r ON r.id = usr.role_id
    WHERE usr.user_id = p_user_id
    AND (r.permissions @> '["*"]'::jsonb OR r.permissions @> to_jsonb(p_permission));

    IF v_permissions IS NOT NULL THEN
        RETURN TRUE;
    END IF;

    -- Check organization-level roles
    SELECT r.permissions INTO v_permissions
    FROM user_organization_roles uor
    JOIN roles r ON r.id = uor.role_id
    WHERE uor.user_id = p_user_id
    AND uor.organization_id = p_organization_id
    AND uor.status = 'active'
    AND (r.permissions @> '["*"]'::jsonb OR r.permissions @> to_jsonb(p_permission));

    RETURN v_permissions IS NOT NULL;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Function to get user's role in organization
CREATE OR REPLACE FUNCTION get_user_org_role(
    p_user_id UUID,
    p_organization_id UUID
) RETURNS TABLE (
    role_name VARCHAR,
    role_display_name VARCHAR,
    permissions JSONB
) AS $$
BEGIN
    RETURN QUERY
    SELECT r.name, r.display_name, r.permissions
    FROM user_organization_roles uor
    JOIN roles r ON r.id = uor.role_id
    WHERE uor.user_id = p_user_id
    AND uor.organization_id = p_organization_id
    AND uor.status = 'active';
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Function to check if user is super_admin
CREATE OR REPLACE FUNCTION is_super_admin(p_user_id UUID) RETURNS BOOLEAN AS $$
BEGIN
    RETURN EXISTS (
        SELECT 1 FROM user_system_roles usr
        JOIN roles r ON r.id = usr.role_id
        WHERE usr.user_id = p_user_id
        AND r.name = 'super_admin'
    );
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- ============================================================================
-- UPDATE EXISTING USERS TABLE
-- Remove the simple 'role' column and use the new RBAC system
-- ============================================================================
-- Note: We keep the 'role' column for backwards compatibility but it's deprecated
-- New code should use user_organization_roles and user_system_roles

-- ============================================================================
-- ROW LEVEL SECURITY
-- ============================================================================
ALTER TABLE roles ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_organization_roles ENABLE ROW LEVEL SECURITY;
ALTER TABLE user_system_roles ENABLE ROW LEVEL SECURITY;
ALTER TABLE organization_invitations ENABLE ROW LEVEL SECURITY;
ALTER TABLE permission_audit_log ENABLE ROW LEVEL SECURITY;

-- Roles are readable by all authenticated users
CREATE POLICY "Roles are readable by authenticated users" ON roles
    FOR SELECT USING (true);

-- Users can view their own organization roles
CREATE POLICY "Users can view own org roles" ON user_organization_roles
    FOR SELECT USING (user_id = auth.uid());

-- Org admins can manage roles in their organization
CREATE POLICY "Org admins can manage org roles" ON user_organization_roles
    FOR ALL USING (
        organization_id IN (
            SELECT uor.organization_id FROM user_organization_roles uor
            JOIN roles r ON r.id = uor.role_id
            WHERE uor.user_id = auth.uid()
            AND r.name = 'org_admin'
            AND uor.status = 'active'
        )
    );

-- System roles only viewable by the user themselves
CREATE POLICY "Users can view own system roles" ON user_system_roles
    FOR SELECT USING (user_id = auth.uid());

-- Invitations viewable by org admins
CREATE POLICY "Org admins can view invitations" ON organization_invitations
    FOR SELECT USING (
        organization_id IN (
            SELECT uor.organization_id FROM user_organization_roles uor
            JOIN roles r ON r.id = uor.role_id
            WHERE uor.user_id = auth.uid()
            AND r.name = 'org_admin'
            AND uor.status = 'active'
        )
    );

-- Audit log viewable by super admins only (handled in application)
CREATE POLICY "Audit log restricted" ON permission_audit_log
    FOR SELECT USING (false);  -- All access through application with super_admin check
