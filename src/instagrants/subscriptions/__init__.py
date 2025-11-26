"""Subscription and billing management module."""

from .service import (
    SubscriptionService,
    get_subscription_service,
    SubscriptionTier,
    LimitType,
    Feature,
    UsageTracker,
)
from .dependencies import (
    require_ai_generation_limit,
    require_storage_limit,
    require_proposal_limit,
    require_user_limit,
    require_document_limit,
    require_grant_matching,
    require_advanced_templates,
    require_export_pdf,
    require_export_docx,
    require_analytics,
    require_api_access,
    check_limit,
    check_feature,
    track_ai_usage,
    track_storage_usage,
)

__all__ = [
    # Service
    "SubscriptionService",
    "get_subscription_service",
    "SubscriptionTier",
    "LimitType",
    "Feature",
    "UsageTracker",
    # Limit dependencies
    "require_ai_generation_limit",
    "require_storage_limit",
    "require_proposal_limit",
    "require_user_limit",
    "require_document_limit",
    # Feature dependencies
    "require_grant_matching",
    "require_advanced_templates",
    "require_export_pdf",
    "require_export_docx",
    "require_analytics",
    "require_api_access",
    # Factory functions
    "check_limit",
    "check_feature",
    # Usage tracking
    "track_ai_usage",
    "track_storage_usage",
]
