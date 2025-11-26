"""Subscription service for managing organization plans and usage limits.

This module provides:
- Subscription status and limit checking
- Usage tracking (storage, AI generations, users, proposals)
- Feature flag checking
- Limit enforcement for API routes
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Optional
from dataclasses import dataclass

from instagrants.db.client import get_admin_client


class SubscriptionTier(str, Enum):
    """Available subscription tiers."""
    FREE = "free"
    ESSENTIALS = "essentials"
    PROFESSIONAL = "professional"
    ENTERPRISE = "enterprise"


class LimitType(str, Enum):
    """Types of usage limits."""
    STORAGE = "storage"
    AI_GENERATIONS = "ai_generations"
    USERS = "users"
    PROPOSALS = "proposals"
    DOCUMENTS = "documents"


class Feature(str, Enum):
    """Available features that can be enabled/disabled by tier."""
    GRANT_SEARCH = "grant_search"
    BASIC_TEMPLATES = "basic_templates"
    GRANT_MATCHING = "grant_matching"
    ADVANCED_TEMPLATES = "advanced_templates"
    EMAIL_SUPPORT = "email_support"
    PRIORITY_SUPPORT = "priority_support"
    DEDICATED_SUPPORT = "dedicated_support"
    EXPORT_PDF = "export_pdf"
    EXPORT_DOCX = "export_docx"
    ANALYTICS = "analytics"
    ADVANCED_ANALYTICS = "advanced_analytics"
    API_ACCESS = "api_access"
    SSO = "sso"
    WHITE_LABEL = "white_label"


@dataclass
class OrganizationLimits:
    """Organization's effective limits based on subscription."""
    max_users: int
    max_storage_bytes: int
    max_ai_generations: int
    max_active_proposals: int
    max_documents: Optional[int]
    features: dict

    def is_unlimited(self, limit_type: LimitType) -> bool:
        """Check if a limit type is unlimited (-1)."""
        mapping = {
            LimitType.STORAGE: self.max_storage_bytes,
            LimitType.AI_GENERATIONS: self.max_ai_generations,
            LimitType.USERS: self.max_users,
            LimitType.PROPOSALS: self.max_active_proposals,
            LimitType.DOCUMENTS: self.max_documents,
        }
        value = mapping.get(limit_type)
        return value == -1 or value is None


@dataclass
class CurrentUsage:
    """Organization's current usage."""
    storage_bytes_used: int
    ai_generations_used: int
    ai_generations_reset_at: datetime
    active_proposals_count: int
    active_users_count: int
    documents_count: int


class UsageTracker:
    """Tracks and increments usage for an organization."""

    def __init__(self, organization_id: str):
        self.organization_id = organization_id
        self._client = None

    @property
    def client(self):
        if self._client is None:
            self._client = get_admin_client()
        return self._client

    async def increment_ai_generations(self, count: int = 1) -> bool:
        """Increment AI generation usage. Returns True if successful."""
        try:
            # Get current usage
            result = self.client.table("current_usage").select(
                "ai_generations_used"
            ).eq("organization_id", self.organization_id).execute()

            if not result.data:
                # Initialize usage record
                self.client.table("current_usage").insert({
                    "organization_id": self.organization_id,
                    "ai_generations_used": count,
                }).execute()
            else:
                current = result.data[0]["ai_generations_used"] or 0
                self.client.table("current_usage").update({
                    "ai_generations_used": current + count,
                    "updated_at": datetime.now(timezone.utc).isoformat(),
                }).eq("organization_id", self.organization_id).execute()

            return True
        except Exception:
            return False

    async def increment_storage(self, bytes_added: int) -> bool:
        """Increment storage usage. Returns True if successful."""
        try:
            result = self.client.table("current_usage").select(
                "storage_bytes_used"
            ).eq("organization_id", self.organization_id).execute()

            if not result.data:
                self.client.table("current_usage").insert({
                    "organization_id": self.organization_id,
                    "storage_bytes_used": bytes_added,
                }).execute()
            else:
                current = result.data[0]["storage_bytes_used"] or 0
                self.client.table("current_usage").update({
                    "storage_bytes_used": current + bytes_added,
                    "updated_at": datetime.now(timezone.utc).isoformat(),
                }).eq("organization_id", self.organization_id).execute()

            return True
        except Exception:
            return False

    async def decrement_storage(self, bytes_removed: int) -> bool:
        """Decrement storage usage. Returns True if successful."""
        try:
            result = self.client.table("current_usage").select(
                "storage_bytes_used"
            ).eq("organization_id", self.organization_id).execute()

            if result.data:
                current = result.data[0]["storage_bytes_used"] or 0
                new_value = max(0, current - bytes_removed)
                self.client.table("current_usage").update({
                    "storage_bytes_used": new_value,
                    "updated_at": datetime.now(timezone.utc).isoformat(),
                }).eq("organization_id", self.organization_id).execute()

            return True
        except Exception:
            return False

    async def refresh_counts(self) -> bool:
        """Refresh cached counts from actual data."""
        try:
            # Count active proposals
            proposals = self.client.table("proposals").select(
                "id", count="exact"
            ).eq("organization_id", self.organization_id).in_(
                "status", ["draft", "in_progress", "submitted"]
            ).execute()
            proposals_count = proposals.count or 0

            # Count active users
            users = self.client.table("user_organization_roles").select(
                "id", count="exact"
            ).eq("organization_id", self.organization_id).eq(
                "status", "active"
            ).execute()
            users_count = users.count or 0

            # Count documents
            docs = self.client.table("documents").select(
                "id", count="exact"
            ).eq("organization_id", self.organization_id).execute()
            docs_count = docs.count or 0

            # Update current_usage
            self.client.table("current_usage").upsert({
                "organization_id": self.organization_id,
                "active_proposals_count": proposals_count,
                "active_users_count": users_count,
                "documents_count": docs_count,
                "updated_at": datetime.now(timezone.utc).isoformat(),
            }).execute()

            return True
        except Exception:
            return False

    async def log_ai_usage(
        self,
        generation_type: str,
        user_id: Optional[str] = None,
        section_name: Optional[str] = None,
        prompt_tokens: int = 0,
        completion_tokens: int = 0,
        model: Optional[str] = None,
        estimated_cost_cents: int = 0,
    ) -> bool:
        """Log detailed AI usage for analytics."""
        try:
            self.client.table("ai_usage_log").insert({
                "organization_id": self.organization_id,
                "user_id": user_id,
                "generation_type": generation_type,
                "section_name": section_name,
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": prompt_tokens + completion_tokens,
                "model": model,
                "estimated_cost_cents": estimated_cost_cents,
            }).execute()
            return True
        except Exception:
            return False


class SubscriptionService:
    """Service for managing subscriptions and checking limits."""

    def __init__(self):
        self._client = None

    @property
    def client(self):
        if self._client is None:
            self._client = get_admin_client()
        return self._client

    async def get_subscription(self, organization_id: str) -> Optional[dict]:
        """Get organization's current subscription."""
        result = self.client.table("organization_subscriptions").select(
            "*, subscription_plans(*)"
        ).eq("organization_id", organization_id).in_(
            "status", ["active", "trialing"]
        ).execute()

        return result.data[0] if result.data else None

    async def get_limits(self, organization_id: str) -> Optional[OrganizationLimits]:
        """Get organization's effective limits."""
        subscription = await self.get_subscription(organization_id)

        if not subscription:
            return None

        plan = subscription.get("subscription_plans", {})

        # Apply custom overrides if set
        return OrganizationLimits(
            max_users=subscription.get("custom_max_users") or plan.get("max_users", 1),
            max_storage_bytes=subscription.get("custom_max_storage_bytes") or plan.get("max_storage_bytes", 104857600),
            max_ai_generations=subscription.get("custom_max_ai_generations") or plan.get("max_ai_generations_monthly", 5),
            max_active_proposals=plan.get("max_active_proposals", 1),
            max_documents=plan.get("max_documents"),
            features=subscription.get("custom_features") or plan.get("features", {}),
        )

    async def get_current_usage(self, organization_id: str) -> Optional[CurrentUsage]:
        """Get organization's current usage."""
        result = self.client.table("current_usage").select("*").eq(
            "organization_id", organization_id
        ).execute()

        if not result.data:
            return CurrentUsage(
                storage_bytes_used=0,
                ai_generations_used=0,
                ai_generations_reset_at=datetime.now(timezone.utc),
                active_proposals_count=0,
                active_users_count=0,
                documents_count=0,
            )

        data = result.data[0]
        return CurrentUsage(
            storage_bytes_used=data.get("storage_bytes_used", 0),
            ai_generations_used=data.get("ai_generations_used", 0),
            ai_generations_reset_at=datetime.fromisoformat(
                data.get("ai_generations_reset_at", datetime.now(timezone.utc).isoformat())
            ),
            active_proposals_count=data.get("active_proposals_count", 0),
            active_users_count=data.get("active_users_count", 0),
            documents_count=data.get("documents_count", 0),
        )

    async def check_limit(
        self,
        organization_id: str,
        limit_type: LimitType,
        increment: int = 1,
    ) -> tuple[bool, str]:
        """Check if organization can perform action within limits.

        Returns:
            Tuple of (allowed: bool, message: str)
        """
        limits = await self.get_limits(organization_id)

        if not limits:
            return False, "No active subscription found"

        # Unlimited check
        if limits.is_unlimited(limit_type):
            return True, "Unlimited"

        usage = await self.get_current_usage(organization_id)

        if limit_type == LimitType.STORAGE:
            current = usage.storage_bytes_used if usage else 0
            max_val = limits.max_storage_bytes
            if current + increment > max_val:
                return False, f"Storage limit exceeded ({current // 1024 // 1024}MB / {max_val // 1024 // 1024}MB)"

        elif limit_type == LimitType.AI_GENERATIONS:
            current = usage.ai_generations_used if usage else 0
            max_val = limits.max_ai_generations
            if current + increment > max_val:
                return False, f"AI generation limit exceeded ({current} / {max_val} this month)"

        elif limit_type == LimitType.USERS:
            current = usage.active_users_count if usage else 0
            max_val = limits.max_users
            if current + increment > max_val:
                return False, f"User limit exceeded ({current} / {max_val})"

        elif limit_type == LimitType.PROPOSALS:
            current = usage.active_proposals_count if usage else 0
            max_val = limits.max_active_proposals
            if current + increment > max_val:
                return False, f"Active proposal limit exceeded ({current} / {max_val})"

        elif limit_type == LimitType.DOCUMENTS:
            if limits.max_documents is None:
                return True, "Unlimited"
            current = usage.documents_count if usage else 0
            max_val = limits.max_documents
            if current + increment > max_val:
                return False, f"Document limit exceeded ({current} / {max_val})"

        return True, "Within limits"

    async def has_feature(self, organization_id: str, feature: Feature) -> bool:
        """Check if organization has access to a feature."""
        limits = await self.get_limits(organization_id)

        if not limits:
            return False

        return limits.features.get(feature.value, False)

    async def get_subscription_status(self, organization_id: str) -> dict:
        """Get comprehensive subscription status for dashboard display."""
        subscription = await self.get_subscription(organization_id)
        limits = await self.get_limits(organization_id)
        usage = await self.get_current_usage(organization_id)

        if not subscription:
            return {
                "has_subscription": False,
                "tier": None,
                "status": None,
            }

        plan = subscription.get("subscription_plans", {})

        return {
            "has_subscription": True,
            "tier": plan.get("name"),
            "tier_display_name": plan.get("display_name"),
            "status": subscription.get("status"),
            "billing_cycle": subscription.get("billing_cycle"),
            "current_period_end": subscription.get("current_period_end"),
            "trial_ends_at": subscription.get("trial_ends_at"),
            "limits": {
                "users": {
                    "used": usage.active_users_count if usage else 0,
                    "max": limits.max_users if limits else 1,
                    "unlimited": limits.is_unlimited(LimitType.USERS) if limits else False,
                },
                "storage": {
                    "used_bytes": usage.storage_bytes_used if usage else 0,
                    "used_mb": (usage.storage_bytes_used if usage else 0) // 1024 // 1024,
                    "max_bytes": limits.max_storage_bytes if limits else 104857600,
                    "max_mb": (limits.max_storage_bytes if limits else 104857600) // 1024 // 1024,
                    "unlimited": limits.is_unlimited(LimitType.STORAGE) if limits else False,
                },
                "ai_generations": {
                    "used": usage.ai_generations_used if usage else 0,
                    "max": limits.max_ai_generations if limits else 5,
                    "unlimited": limits.is_unlimited(LimitType.AI_GENERATIONS) if limits else False,
                    "resets_at": usage.ai_generations_reset_at.isoformat() if usage else None,
                },
                "proposals": {
                    "used": usage.active_proposals_count if usage else 0,
                    "max": limits.max_active_proposals if limits else 1,
                    "unlimited": limits.is_unlimited(LimitType.PROPOSALS) if limits else False,
                },
            },
            "features": limits.features if limits else {},
        }

    def get_tracker(self, organization_id: str) -> UsageTracker:
        """Get a usage tracker for an organization."""
        return UsageTracker(organization_id)


# Global service instance
_subscription_service: Optional[SubscriptionService] = None


def get_subscription_service() -> SubscriptionService:
    """Get the global subscription service instance."""
    global _subscription_service
    if _subscription_service is None:
        _subscription_service = SubscriptionService()
    return _subscription_service
