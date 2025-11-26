"""Subscription and billing API routes."""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Depends, Request
from pydantic import BaseModel

from instagrants.api.routes.auth import require_auth
from instagrants.db.client import get_admin_client
from instagrants.subscriptions.service import (
    get_subscription_service,
    LimitType,
    Feature,
)
from instagrants.billing.stripe_service import get_stripe_service

router = APIRouter()


class CheckoutRequest(BaseModel):
    """Request body for creating checkout session."""
    plan_name: str
    billing_cycle: str = "monthly"
    success_url: Optional[str] = None
    cancel_url: Optional[str] = None


def get_db():
    """Get Supabase client."""
    return get_admin_client()


@router.get("/plans")
async def list_plans():
    """List all available subscription plans.

    This is a public endpoint for the pricing page.
    """
    db = get_db()
    result = db.table("subscription_plans").select("*").eq(
        "is_active", True
    ).eq("is_public", True).order("sort_order").execute()

    plans = []
    for plan in result.data or []:
        plans.append({
            "id": plan["id"],
            "name": plan["name"],
            "display_name": plan["display_name"],
            "description": plan["description"],
            "price_monthly": float(plan["price_monthly"]),
            "price_yearly": float(plan["price_yearly"]) if plan["price_yearly"] else None,
            "currency": plan["currency"],
            "limits": {
                "users": plan["max_users"],
                "storage_mb": plan["max_storage_bytes"] // 1024 // 1024 if plan["max_storage_bytes"] > 0 else "unlimited",
                "ai_generations_monthly": plan["max_ai_generations_monthly"] if plan["max_ai_generations_monthly"] > 0 else "unlimited",
                "active_proposals": plan["max_active_proposals"] if plan["max_active_proposals"] > 0 else "unlimited",
            },
            "features": plan["features"],
        })

    return {"plans": plans}


@router.get("/current")
async def get_current_subscription(
    user: dict = Depends(require_auth),
):
    """Get the current user's organization subscription status."""
    org_id = user.get("organization_id")

    if not org_id:
        raise HTTPException(
            status_code=400,
            detail="User is not associated with an organization",
        )

    service = get_subscription_service()
    status = await service.get_subscription_status(org_id)

    return status


@router.get("/usage")
async def get_usage(
    organization_id: Optional[UUID] = Query(None, description="Organization ID (admin only)"),
    user: dict = Depends(require_auth),
):
    """Get usage statistics for an organization.

    Regular users get their own org's usage.
    Admins can query any org by passing organization_id.
    """
    # Determine which org to query
    if organization_id:
        # Verify admin access
        db = get_db()
        access = db.table("user_organization_roles").select(
            "roles(name)"
        ).eq("user_id", user["id"]).eq(
            "organization_id", str(organization_id)
        ).eq("status", "active").execute()

        if not access.data:
            raise HTTPException(status_code=403, detail="Access denied")

        role_name = access.data[0].get("roles", {}).get("name", "")
        if role_name not in ("org_admin", "super_admin"):
            raise HTTPException(
                status_code=403,
                detail="Only admins can view usage for other organizations",
            )
        org_id = str(organization_id)
    else:
        org_id = user.get("organization_id")
        if not org_id:
            raise HTTPException(
                status_code=400,
                detail="User is not associated with an organization",
            )

    service = get_subscription_service()
    status = await service.get_subscription_status(org_id)

    return {
        "organization_id": org_id,
        "subscription": {
            "tier": status.get("tier"),
            "tier_display_name": status.get("tier_display_name"),
            "status": status.get("status"),
        },
        "usage": status.get("limits", {}),
    }


@router.get("/check-limit/{limit_type}")
async def check_limit(
    limit_type: str,
    increment: int = Query(1, ge=1, description="Amount to check"),
    user: dict = Depends(require_auth),
):
    """Check if an action is allowed within subscription limits.

    Useful for client-side validation before attempting an action.
    """
    org_id = user.get("organization_id")

    if not org_id:
        raise HTTPException(
            status_code=400,
            detail="User is not associated with an organization",
        )

    try:
        lt = LimitType(limit_type)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid limit type: {limit_type}. Valid types: {[t.value for t in LimitType]}",
        )

    service = get_subscription_service()
    allowed, message = await service.check_limit(org_id, lt, increment)

    return {
        "limit_type": limit_type,
        "increment": increment,
        "allowed": allowed,
        "message": message,
    }


@router.get("/check-feature/{feature}")
async def check_feature(
    feature: str,
    user: dict = Depends(require_auth),
):
    """Check if a feature is available for the organization."""
    org_id = user.get("organization_id")

    if not org_id:
        raise HTTPException(
            status_code=400,
            detail="User is not associated with an organization",
        )

    try:
        feat = Feature(feature)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid feature: {feature}. Valid features: {[f.value for f in Feature]}",
        )

    service = get_subscription_service()
    has_access = await service.has_feature(org_id, feat)

    return {
        "feature": feature,
        "has_access": has_access,
    }


@router.get("/invoices")
async def list_invoices(
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user: dict = Depends(require_auth),
):
    """List billing invoices for the organization.

    Requires org_admin role.
    """
    org_id = user.get("organization_id")

    if not org_id:
        raise HTTPException(
            status_code=400,
            detail="User is not associated with an organization",
        )

    # Verify admin role
    db = get_db()
    access = db.table("user_organization_roles").select(
        "roles(name)"
    ).eq("user_id", user["id"]).eq(
        "organization_id", org_id
    ).eq("status", "active").execute()

    if not access.data:
        raise HTTPException(status_code=403, detail="Access denied")

    role_name = access.data[0].get("roles", {}).get("name", "")
    if role_name not in ("org_admin", "super_admin"):
        raise HTTPException(
            status_code=403,
            detail="Only admins can view invoices",
        )

    # Get invoices
    result = db.table("billing_invoices").select("*").eq(
        "organization_id", org_id
    ).order("created_at", desc=True).range(offset, offset + limit - 1).execute()

    # Get total count
    count_result = db.table("billing_invoices").select(
        "id", count="exact"
    ).eq("organization_id", org_id).execute()

    return {
        "invoices": result.data or [],
        "total": count_result.count or 0,
        "limit": limit,
        "offset": offset,
    }


@router.get("/ai-usage")
async def get_ai_usage(
    days: int = Query(30, ge=1, le=365, description="Number of days to include"),
    user: dict = Depends(require_auth),
):
    """Get detailed AI usage history for analytics.

    Requires org_admin role or analytics feature.
    """
    org_id = user.get("organization_id")

    if not org_id:
        raise HTTPException(
            status_code=400,
            detail="User is not associated with an organization",
        )

    service = get_subscription_service()

    # Check if user has analytics access
    has_analytics = await service.has_feature(org_id, Feature.ANALYTICS)
    if not has_analytics:
        raise HTTPException(
            status_code=403,
            detail="Analytics feature not available on your plan. Please upgrade.",
        )

    # Get AI usage logs
    db = get_db()
    from datetime import datetime, timedelta, timezone
    cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()

    result = db.table("ai_usage_log").select("*").eq(
        "organization_id", org_id
    ).gte("created_at", cutoff).order("created_at", desc=True).execute()

    # Aggregate by type
    by_type = {}
    total_tokens = 0
    total_cost_cents = 0

    for log in result.data or []:
        gen_type = log.get("generation_type", "unknown")
        if gen_type not in by_type:
            by_type[gen_type] = {"count": 0, "tokens": 0, "cost_cents": 0}
        by_type[gen_type]["count"] += 1
        by_type[gen_type]["tokens"] += log.get("total_tokens", 0)
        by_type[gen_type]["cost_cents"] += log.get("estimated_cost_cents", 0)
        total_tokens += log.get("total_tokens", 0)
        total_cost_cents += log.get("estimated_cost_cents", 0)

    return {
        "period_days": days,
        "total_generations": len(result.data or []),
        "total_tokens": total_tokens,
        "total_cost_cents": total_cost_cents,
        "by_type": by_type,
        "recent_logs": (result.data or [])[:50],  # Last 50 entries
    }


# =========================================================================
# STRIPE BILLING ENDPOINTS
# =========================================================================


@router.post("/checkout")
async def create_checkout_session(
    request: CheckoutRequest,
    user: dict = Depends(require_auth),
):
    """Create a Stripe Checkout session for subscription upgrade.

    Requires org_admin role.
    """
    org_id = user.get("organization_id")

    if not org_id:
        raise HTTPException(
            status_code=400,
            detail="User is not associated with an organization",
        )

    # Verify admin role
    db = get_db()
    access = db.table("user_organization_roles").select(
        "roles(name)"
    ).eq("user_id", user["id"]).eq(
        "organization_id", org_id
    ).eq("status", "active").execute()

    if not access.data:
        raise HTTPException(status_code=403, detail="Access denied")

    role_name = access.data[0].get("roles", {}).get("name", "")
    if role_name not in ("org_admin", "super_admin"):
        raise HTTPException(
            status_code=403,
            detail="Only admins can manage subscriptions",
        )

    stripe_service = get_stripe_service()

    if not stripe_service.is_configured:
        raise HTTPException(
            status_code=503,
            detail="Billing is not configured. Please contact support.",
        )

    try:
        result = await stripe_service.create_checkout_session(
            organization_id=org_id,
            plan_name=request.plan_name,
            billing_cycle=request.billing_cycle,
            success_url=request.success_url,
            cancel_url=request.cancel_url,
            customer_email=user.get("email"),
        )

        return result

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/portal")
async def create_portal_session(
    return_url: Optional[str] = None,
    user: dict = Depends(require_auth),
):
    """Create a Stripe Customer Portal session.

    Allows customers to manage their subscription, payment methods, and invoices.
    """
    org_id = user.get("organization_id")

    if not org_id:
        raise HTTPException(
            status_code=400,
            detail="User is not associated with an organization",
        )

    stripe_service = get_stripe_service()

    if not stripe_service.is_configured:
        raise HTTPException(
            status_code=503,
            detail="Billing is not configured. Please contact support.",
        )

    try:
        result = await stripe_service.create_portal_session(
            organization_id=org_id,
            return_url=return_url,
        )

        return result

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/cancel")
async def cancel_subscription(
    at_period_end: bool = True,
    user: dict = Depends(require_auth),
):
    """Cancel the organization's subscription.

    Args:
        at_period_end: If True (default), cancel at end of billing period.
                       If False, cancel immediately.

    Requires org_admin role.
    """
    org_id = user.get("organization_id")

    if not org_id:
        raise HTTPException(
            status_code=400,
            detail="User is not associated with an organization",
        )

    # Verify admin role
    db = get_db()
    access = db.table("user_organization_roles").select(
        "roles(name)"
    ).eq("user_id", user["id"]).eq(
        "organization_id", org_id
    ).eq("status", "active").execute()

    if not access.data:
        raise HTTPException(status_code=403, detail="Access denied")

    role_name = access.data[0].get("roles", {}).get("name", "")
    if role_name not in ("org_admin", "super_admin"):
        raise HTTPException(
            status_code=403,
            detail="Only admins can cancel subscriptions",
        )

    stripe_service = get_stripe_service()

    if not stripe_service.is_configured:
        raise HTTPException(
            status_code=503,
            detail="Billing is not configured. Please contact support.",
        )

    success = await stripe_service.cancel_subscription(org_id, at_period_end)

    if success:
        return {
            "message": "Subscription canceled" + (" at period end" if at_period_end else " immediately"),
            "at_period_end": at_period_end,
        }
    else:
        raise HTTPException(
            status_code=400,
            detail="Failed to cancel subscription. You may not have an active paid subscription.",
        )


@router.post("/resume")
async def resume_subscription(
    user: dict = Depends(require_auth),
):
    """Resume a subscription that was set to cancel at period end."""
    org_id = user.get("organization_id")

    if not org_id:
        raise HTTPException(
            status_code=400,
            detail="User is not associated with an organization",
        )

    stripe_service = get_stripe_service()

    if not stripe_service.is_configured:
        raise HTTPException(
            status_code=503,
            detail="Billing is not configured. Please contact support.",
        )

    success = await stripe_service.resume_subscription(org_id)

    if success:
        return {"message": "Subscription resumed successfully"}
    else:
        raise HTTPException(
            status_code=400,
            detail="Failed to resume subscription",
        )


@router.post("/webhook")
async def stripe_webhook(request: Request):
    """Handle Stripe webhook events.

    This endpoint receives events from Stripe to keep subscription status in sync.
    """
    payload = await request.body()
    signature = request.headers.get("stripe-signature", "")

    stripe_service = get_stripe_service()

    if not stripe_service.is_configured:
        raise HTTPException(status_code=503, detail="Stripe not configured")

    result = await stripe_service.handle_webhook(payload, signature)

    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])

    return result
