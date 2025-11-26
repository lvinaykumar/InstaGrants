"""FastAPI dependencies for subscription limit enforcement.

These dependencies can be added to routes to enforce subscription limits
before the route handler is executed.

Usage:
    @router.post("/ai/generate")
    async def generate_content(
        user: dict = Depends(require_auth),
        _limit: None = Depends(require_ai_generation_limit),
    ):
        # This will only execute if user is within their AI generation limit
        ...
"""

from fastapi import Depends, HTTPException

from instagrants.api.routes.auth import require_auth
from instagrants.subscriptions.service import (
    get_subscription_service,
    LimitType,
    Feature,
)


async def _check_limit(user: dict, limit_type: LimitType, increment: int = 1) -> None:
    """Internal helper to check limits and raise appropriate errors."""
    org_id = user.get("organization_id")

    if not org_id:
        raise HTTPException(
            status_code=400,
            detail="User is not associated with an organization",
        )

    service = get_subscription_service()
    allowed, message = await service.check_limit(org_id, limit_type, increment)

    if not allowed:
        raise HTTPException(
            status_code=402,  # Payment Required
            detail={
                "error": "limit_exceeded",
                "limit_type": limit_type.value,
                "message": message,
                "upgrade_url": "/settings/billing",
            },
        )


async def _check_feature(user: dict, feature: Feature) -> None:
    """Internal helper to check feature access."""
    org_id = user.get("organization_id")

    if not org_id:
        raise HTTPException(
            status_code=400,
            detail="User is not associated with an organization",
        )

    service = get_subscription_service()
    has_access = await service.has_feature(org_id, feature)

    if not has_access:
        raise HTTPException(
            status_code=402,  # Payment Required
            detail={
                "error": "feature_not_available",
                "feature": feature.value,
                "message": f"The '{feature.value}' feature is not available on your plan. Please upgrade.",
                "upgrade_url": "/settings/billing",
            },
        )


# =========================================================================
# LIMIT DEPENDENCIES
# =========================================================================


async def require_ai_generation_limit(
    user: dict = Depends(require_auth),
) -> None:
    """Dependency that checks AI generation limit before proceeding."""
    await _check_limit(user, LimitType.AI_GENERATIONS, 1)


async def require_storage_limit(
    user: dict = Depends(require_auth),
    file_size: int = 0,
) -> None:
    """Dependency that checks storage limit before proceeding.

    Note: This needs to be called manually with file_size, not as a simple dependency.
    """
    await _check_limit(user, LimitType.STORAGE, file_size)


async def require_proposal_limit(
    user: dict = Depends(require_auth),
) -> None:
    """Dependency that checks active proposal limit before creating new proposal."""
    await _check_limit(user, LimitType.PROPOSALS, 1)


async def require_user_limit(
    user: dict = Depends(require_auth),
) -> None:
    """Dependency that checks user limit before adding new user to org."""
    await _check_limit(user, LimitType.USERS, 1)


async def require_document_limit(
    user: dict = Depends(require_auth),
) -> None:
    """Dependency that checks document limit before uploading."""
    await _check_limit(user, LimitType.DOCUMENTS, 1)


# =========================================================================
# FEATURE DEPENDENCIES
# =========================================================================


async def require_grant_matching(
    user: dict = Depends(require_auth),
) -> None:
    """Dependency that requires grant_matching feature."""
    await _check_feature(user, Feature.GRANT_MATCHING)


async def require_advanced_templates(
    user: dict = Depends(require_auth),
) -> None:
    """Dependency that requires advanced_templates feature."""
    await _check_feature(user, Feature.ADVANCED_TEMPLATES)


async def require_export_pdf(
    user: dict = Depends(require_auth),
) -> None:
    """Dependency that requires export_pdf feature."""
    await _check_feature(user, Feature.EXPORT_PDF)


async def require_export_docx(
    user: dict = Depends(require_auth),
) -> None:
    """Dependency that requires export_docx feature."""
    await _check_feature(user, Feature.EXPORT_DOCX)


async def require_analytics(
    user: dict = Depends(require_auth),
) -> None:
    """Dependency that requires analytics feature."""
    await _check_feature(user, Feature.ANALYTICS)


async def require_api_access(
    user: dict = Depends(require_auth),
) -> None:
    """Dependency that requires api_access feature."""
    await _check_feature(user, Feature.API_ACCESS)


# =========================================================================
# FACTORY FUNCTIONS FOR CUSTOM LIMITS
# =========================================================================


def check_limit(limit_type: LimitType, increment: int = 1):
    """Factory function to create a limit-checking dependency.

    Usage:
        @router.post("/upload")
        async def upload(
            user: dict = Depends(require_auth),
            _limit: None = Depends(check_limit(LimitType.STORAGE, 1024*1024)),
        ):
            ...
    """
    async def dependency(user: dict = Depends(require_auth)):
        await _check_limit(user, limit_type, increment)

    return dependency


def check_feature(feature: Feature):
    """Factory function to create a feature-checking dependency.

    Usage:
        @router.get("/analytics")
        async def get_analytics(
            user: dict = Depends(require_auth),
            _feature: None = Depends(check_feature(Feature.ANALYTICS)),
        ):
            ...
    """
    async def dependency(user: dict = Depends(require_auth)):
        await _check_feature(user, feature)

    return dependency


# =========================================================================
# USAGE TRACKING HELPERS
# =========================================================================


async def track_ai_usage(
    organization_id: str,
    user_id: str,
    generation_type: str,
    section_name: str = None,
    prompt_tokens: int = 0,
    completion_tokens: int = 0,
    model: str = None,
) -> None:
    """Track AI usage after a successful generation.

    Call this after AI generation completes successfully.
    """
    service = get_subscription_service()
    tracker = service.get_tracker(organization_id)

    # Increment count
    await tracker.increment_ai_generations(1)

    # Log detailed usage
    # Estimate cost based on model and tokens
    # GPT-4o-mini: ~$0.15/1M input, ~$0.60/1M output
    estimated_cost = (prompt_tokens * 0.00015 + completion_tokens * 0.0006) * 100  # cents

    await tracker.log_ai_usage(
        generation_type=generation_type,
        user_id=user_id,
        section_name=section_name,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
        model=model,
        estimated_cost_cents=int(estimated_cost),
    )


async def track_storage_usage(
    organization_id: str,
    bytes_change: int,
) -> None:
    """Track storage usage change (positive for upload, negative for delete)."""
    service = get_subscription_service()
    tracker = service.get_tracker(organization_id)

    if bytes_change > 0:
        await tracker.increment_storage(bytes_change)
    elif bytes_change < 0:
        await tracker.decrement_storage(abs(bytes_change))
