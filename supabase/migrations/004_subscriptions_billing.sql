-- InstaGrants Subscription & Billing System
-- ============================================================================
--
-- SUBSCRIPTION TIERS:
--
-- FREE (Starter):
--   - 1 user
--   - 100MB storage
--   - 5 AI generations/month
--   - 1 active proposal
--   - Basic grant search
--
-- ESSENTIALS ($29/mo):
--   - 3 users
--   - 1GB storage
--   - 50 AI generations/month
--   - 5 active proposals
--   - Grant matching
--   - Email support
--
-- PROFESSIONAL ($79/mo):
--   - 10 users
--   - 10GB storage
--   - 200 AI generations/month
--   - Unlimited proposals
--   - Advanced analytics
--   - Priority support
--   - Export to PDF/DOCX
--
-- ENTERPRISE (Custom):
--   - Unlimited users
--   - Custom storage
--   - Custom AI limits
--   - White-label options
--   - Dedicated support
--   - API access
--   - SSO/SAML
--
-- ============================================================================

-- ============================================================================
-- SUBSCRIPTION PLANS (Product catalog)
-- ============================================================================
CREATE TABLE subscription_plans (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(50) UNIQUE NOT NULL,
    display_name VARCHAR(100) NOT NULL,
    description TEXT,

    -- Pricing
    price_monthly DECIMAL(10, 2) NOT NULL DEFAULT 0,
    price_yearly DECIMAL(10, 2),  -- Discounted annual price
    currency VARCHAR(3) DEFAULT 'USD',

    -- Limits
    max_users INTEGER NOT NULL DEFAULT 1,
    max_storage_bytes BIGINT NOT NULL DEFAULT 104857600,  -- 100MB default
    max_ai_generations_monthly INTEGER NOT NULL DEFAULT 5,
    max_active_proposals INTEGER NOT NULL DEFAULT 1,
    max_documents INTEGER DEFAULT NULL,  -- NULL = unlimited

    -- Feature flags
    features JSONB DEFAULT '{}'::jsonb,

    -- Stripe integration (for future)
    stripe_price_id_monthly VARCHAR(100),
    stripe_price_id_yearly VARCHAR(100),
    stripe_product_id VARCHAR(100),

    -- Status
    is_active BOOLEAN DEFAULT TRUE,
    is_public BOOLEAN DEFAULT TRUE,  -- Show on pricing page
    sort_order INTEGER DEFAULT 0,

    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Insert default plans
INSERT INTO subscription_plans (
    name, display_name, description,
    price_monthly, price_yearly,
    max_users, max_storage_bytes, max_ai_generations_monthly, max_active_proposals,
    features, sort_order
) VALUES
    (
        'free', 'Starter', 'Perfect for small nonprofits just getting started with grant writing',
        0, 0,
        1, 104857600, 5, 1,  -- 100MB, 5 AI generations, 1 active proposal
        '{"grant_search": true, "grant_matching": true, "basic_templates": true, "email_support": false, "export_pdf": false, "analytics": false, "api_access": false}'::jsonb,
        1
    ),
    (
        'essentials', 'Essentials', 'For growing organizations with regular grant applications',
        29.00, 290.00,
        3, 1073741824, 50, 5,  -- 1GB
        '{"grant_search": true, "basic_templates": true, "grant_matching": true, "email_support": true, "export_pdf": false, "analytics": false, "api_access": false}'::jsonb,
        2
    ),
    (
        'professional', 'Professional', 'Full-featured solution for active grant seekers',
        79.00, 790.00,
        10, 10737418240, 200, -1,  -- 10GB, -1 = unlimited proposals
        '{"grant_search": true, "basic_templates": true, "grant_matching": true, "advanced_templates": true, "email_support": true, "priority_support": true, "export_pdf": true, "export_docx": true, "analytics": true, "api_access": false}'::jsonb,
        3
    ),
    (
        'enterprise', 'Enterprise', 'Custom solution for large organizations and foundations',
        0, 0,  -- Custom pricing
        -1, -1, -1, -1,  -- All unlimited (-1)
        '{"grant_search": true, "basic_templates": true, "grant_matching": true, "advanced_templates": true, "email_support": true, "priority_support": true, "dedicated_support": true, "export_pdf": true, "export_docx": true, "analytics": true, "advanced_analytics": true, "api_access": true, "sso": true, "white_label": true}'::jsonb,
        4
    );

-- ============================================================================
-- ORGANIZATION SUBSCRIPTIONS
-- ============================================================================
CREATE TABLE organization_subscriptions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    plan_id UUID NOT NULL REFERENCES subscription_plans(id),

    -- Billing cycle
    billing_cycle VARCHAR(20) DEFAULT 'monthly' CHECK (billing_cycle IN ('monthly', 'yearly', 'custom')),

    -- Status
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'past_due', 'canceled', 'trialing', 'paused')),

    -- Dates
    started_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    current_period_start TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    current_period_end TIMESTAMP WITH TIME ZONE,
    trial_ends_at TIMESTAMP WITH TIME ZONE,
    canceled_at TIMESTAMP WITH TIME ZONE,

    -- Stripe integration
    stripe_subscription_id VARCHAR(100),
    stripe_customer_id VARCHAR(100),

    -- Custom limits (override plan defaults for enterprise)
    custom_max_users INTEGER,
    custom_max_storage_bytes BIGINT,
    custom_max_ai_generations INTEGER,
    custom_features JSONB,

    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

    UNIQUE(organization_id)  -- One active subscription per org
);

-- ============================================================================
-- USAGE TRACKING
-- ============================================================================
CREATE TABLE usage_records (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,

    -- Usage period
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,

    -- Counts
    storage_bytes_used BIGINT DEFAULT 0,
    ai_generations_used INTEGER DEFAULT 0,
    active_proposals_count INTEGER DEFAULT 0,
    active_users_count INTEGER DEFAULT 0,
    documents_count INTEGER DEFAULT 0,

    -- Detailed breakdown (for billing/analytics)
    ai_tokens_used INTEGER DEFAULT 0,
    api_calls_count INTEGER DEFAULT 0,

    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

    UNIQUE(organization_id, period_start, period_end)
);

-- Current month's usage (easy lookup)
CREATE TABLE current_usage (
    organization_id UUID PRIMARY KEY REFERENCES organizations(id) ON DELETE CASCADE,

    -- Current counts
    storage_bytes_used BIGINT DEFAULT 0,
    ai_generations_used INTEGER DEFAULT 0,
    ai_generations_reset_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

    -- Cached counts (updated periodically)
    active_proposals_count INTEGER DEFAULT 0,
    active_users_count INTEGER DEFAULT 0,
    documents_count INTEGER DEFAULT 0,

    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================================================
-- AI GENERATION LOG (Track each AI call for usage)
-- ============================================================================
CREATE TABLE ai_usage_log (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    user_id UUID REFERENCES users(id) ON DELETE SET NULL,

    -- What was generated
    generation_type VARCHAR(50) NOT NULL,  -- proposal_section, grant_match, keyword_extraction
    section_name VARCHAR(50),

    -- Tokens used
    prompt_tokens INTEGER DEFAULT 0,
    completion_tokens INTEGER DEFAULT 0,
    total_tokens INTEGER DEFAULT 0,

    -- Model info
    model VARCHAR(100),

    -- Cost tracking (in cents)
    estimated_cost_cents INTEGER DEFAULT 0,

    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================================================
-- BILLING HISTORY
-- ============================================================================
CREATE TABLE billing_invoices (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    subscription_id UUID REFERENCES organization_subscriptions(id) ON DELETE SET NULL,

    -- Invoice details
    invoice_number VARCHAR(50) UNIQUE,
    amount_cents INTEGER NOT NULL,
    currency VARCHAR(3) DEFAULT 'USD',
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('draft', 'pending', 'paid', 'void', 'uncollectible')),

    -- Period
    period_start DATE,
    period_end DATE,

    -- Stripe
    stripe_invoice_id VARCHAR(100),
    stripe_payment_intent_id VARCHAR(100),

    -- PDF
    invoice_pdf_url VARCHAR(500),

    -- Dates
    due_date DATE,
    paid_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ============================================================================
-- INDEXES
-- ============================================================================
CREATE INDEX idx_org_subscriptions_org ON organization_subscriptions(organization_id);
CREATE INDEX idx_org_subscriptions_status ON organization_subscriptions(status);
CREATE INDEX idx_org_subscriptions_stripe ON organization_subscriptions(stripe_subscription_id);
CREATE INDEX idx_usage_records_org_period ON usage_records(organization_id, period_start);
CREATE INDEX idx_ai_usage_org_date ON ai_usage_log(organization_id, created_at);
CREATE INDEX idx_billing_invoices_org ON billing_invoices(organization_id);
CREATE INDEX idx_billing_invoices_status ON billing_invoices(status);

-- ============================================================================
-- TRIGGERS
-- ============================================================================
CREATE TRIGGER update_subscription_plans_updated_at
    BEFORE UPDATE ON subscription_plans
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_org_subscriptions_updated_at
    BEFORE UPDATE ON organization_subscriptions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_usage_records_updated_at
    BEFORE UPDATE ON usage_records
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_current_usage_updated_at
    BEFORE UPDATE ON current_usage
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================================================
-- HELPER FUNCTIONS
-- ============================================================================

-- Get organization's effective limits (considering custom overrides)
CREATE OR REPLACE FUNCTION get_org_limits(p_organization_id UUID)
RETURNS TABLE (
    max_users INTEGER,
    max_storage_bytes BIGINT,
    max_ai_generations INTEGER,
    max_active_proposals INTEGER,
    features JSONB
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        COALESCE(os.custom_max_users, sp.max_users) as max_users,
        COALESCE(os.custom_max_storage_bytes, sp.max_storage_bytes) as max_storage_bytes,
        COALESCE(os.custom_max_ai_generations, sp.max_ai_generations_monthly) as max_ai_generations,
        sp.max_active_proposals,
        COALESCE(os.custom_features, sp.features) as features
    FROM organization_subscriptions os
    JOIN subscription_plans sp ON sp.id = os.plan_id
    WHERE os.organization_id = p_organization_id
    AND os.status IN ('active', 'trialing');
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Check if organization can perform action (within limits)
CREATE OR REPLACE FUNCTION check_org_limit(
    p_organization_id UUID,
    p_limit_type VARCHAR,
    p_increment INTEGER DEFAULT 1
) RETURNS BOOLEAN AS $$
DECLARE
    v_current_value BIGINT;
    v_max_value BIGINT;
BEGIN
    -- Get current usage
    SELECT
        CASE p_limit_type
            WHEN 'storage' THEN cu.storage_bytes_used
            WHEN 'ai_generations' THEN cu.ai_generations_used
            WHEN 'users' THEN cu.active_users_count
            WHEN 'proposals' THEN cu.active_proposals_count
            ELSE 0
        END INTO v_current_value
    FROM current_usage cu
    WHERE cu.organization_id = p_organization_id;

    -- Get limit
    SELECT
        CASE p_limit_type
            WHEN 'storage' THEN limits.max_storage_bytes
            WHEN 'ai_generations' THEN limits.max_ai_generations
            WHEN 'users' THEN limits.max_users
            WHEN 'proposals' THEN limits.max_active_proposals
            ELSE -1
        END INTO v_max_value
    FROM get_org_limits(p_organization_id) limits;

    -- -1 means unlimited
    IF v_max_value = -1 THEN
        RETURN TRUE;
    END IF;

    RETURN (COALESCE(v_current_value, 0) + p_increment) <= v_max_value;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Check if org has feature
CREATE OR REPLACE FUNCTION org_has_feature(
    p_organization_id UUID,
    p_feature VARCHAR
) RETURNS BOOLEAN AS $$
DECLARE
    v_features JSONB;
BEGIN
    SELECT features INTO v_features
    FROM get_org_limits(p_organization_id);

    RETURN COALESCE((v_features->>p_feature)::boolean, false);
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- ============================================================================
-- AUTO-CREATE SUBSCRIPTION FOR NEW ORGANIZATIONS
-- ============================================================================
CREATE OR REPLACE FUNCTION create_default_subscription()
RETURNS TRIGGER AS $$
DECLARE
    v_free_plan_id UUID;
BEGIN
    -- Get free plan ID
    SELECT id INTO v_free_plan_id FROM subscription_plans WHERE name = 'free';

    -- Create subscription
    INSERT INTO organization_subscriptions (organization_id, plan_id, status)
    VALUES (NEW.id, v_free_plan_id, 'active');

    -- Initialize usage tracking
    INSERT INTO current_usage (organization_id)
    VALUES (NEW.id);

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER auto_create_subscription
    AFTER INSERT ON organizations
    FOR EACH ROW EXECUTE FUNCTION create_default_subscription();

-- ============================================================================
-- ROW LEVEL SECURITY
-- ============================================================================
ALTER TABLE subscription_plans ENABLE ROW LEVEL SECURITY;
ALTER TABLE organization_subscriptions ENABLE ROW LEVEL SECURITY;
ALTER TABLE usage_records ENABLE ROW LEVEL SECURITY;
ALTER TABLE current_usage ENABLE ROW LEVEL SECURITY;
ALTER TABLE ai_usage_log ENABLE ROW LEVEL SECURITY;
ALTER TABLE billing_invoices ENABLE ROW LEVEL SECURITY;

-- Plans are public read
CREATE POLICY "Plans are publicly readable" ON subscription_plans
    FOR SELECT USING (is_public = true AND is_active = true);

-- Org members can view their subscription
CREATE POLICY "Users can view own org subscription" ON organization_subscriptions
    FOR SELECT USING (
        organization_id IN (
            SELECT organization_id FROM user_organization_roles
            WHERE user_id = auth.uid() AND status = 'active'
        )
    );

-- Only org admins can view usage
CREATE POLICY "Admins can view usage records" ON usage_records
    FOR SELECT USING (
        organization_id IN (
            SELECT uor.organization_id FROM user_organization_roles uor
            JOIN roles r ON r.id = uor.role_id
            WHERE uor.user_id = auth.uid()
            AND uor.status = 'active'
            AND r.name IN ('org_admin', 'super_admin')
        )
    );

CREATE POLICY "Users can view current usage" ON current_usage
    FOR SELECT USING (
        organization_id IN (
            SELECT organization_id FROM user_organization_roles
            WHERE user_id = auth.uid() AND status = 'active'
        )
    );

-- Only admins can view billing
CREATE POLICY "Admins can view invoices" ON billing_invoices
    FOR SELECT USING (
        organization_id IN (
            SELECT uor.organization_id FROM user_organization_roles uor
            JOIN roles r ON r.id = uor.role_id
            WHERE uor.user_id = auth.uid()
            AND uor.status = 'active'
            AND r.name IN ('org_admin', 'super_admin')
        )
    );
