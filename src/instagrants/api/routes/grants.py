"""Grant API routes."""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Depends

from instagrants.db.models import Grant, GrantCreate, GrantMatch
from instagrants.db.client import get_admin_client
from instagrants.api.routes.auth import require_auth

router = APIRouter()


def get_db():
    """Get Supabase client for database operations."""
    return get_admin_client()


@router.get("/", response_model=list[dict])
async def list_grants(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    source_type: Optional[str] = Query(None, description="Filter by source type"),
    status: Optional[str] = Query(None, description="Filter by status"),
    focus_area: Optional[str] = Query(None, description="Filter by focus area"),
):
    """List available grants (paginated with filters)."""
    db = get_db()

    query = db.table("grants").select("*")

    if source_type:
        query = query.eq("source_type", source_type)
    if status:
        query = query.eq("status", status)
    if focus_area:
        query = query.contains("focus_areas", [focus_area])

    result = query.range(skip, skip + limit - 1).order("deadline", desc=False).execute()
    return result.data if result.data else []


@router.get("/search")
async def search_grants(
    q: str = Query(..., min_length=2, description="Search query"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
):
    """Search grants by keyword."""
    db = get_db()

    # Search in title and description using ilike
    result = db.table("grants").select("*").or_(
        f"title.ilike.%{q}%,description.ilike.%{q}%,source_name.ilike.%{q}%"
    ).range(skip, skip + limit - 1).execute()

    return {
        "query": q,
        "results": result.data if result.data else [],
        "total": len(result.data) if result.data else 0,
    }


@router.get("/{grant_id}", response_model=dict)
async def get_grant(grant_id: UUID):
    """Get a grant by ID."""
    db = get_db()
    result = db.table("grants").select("*").eq("id", str(grant_id)).execute()

    if not result.data:
        raise HTTPException(status_code=404, detail="Grant not found")

    return result.data[0]


@router.post("/", response_model=dict)
async def create_grant(
    grant: GrantCreate,
    user: dict = Depends(require_auth),
):
    """Create a new grant (admin only)."""
    db = get_db()

    grant_data = grant.model_dump(exclude_none=True)

    # Convert date to string if present
    if "deadline" in grant_data and grant_data["deadline"]:
        grant_data["deadline"] = grant_data["deadline"].isoformat()

    result = db.table("grants").insert(grant_data).execute()

    if not result.data:
        raise HTTPException(status_code=500, detail="Failed to create grant")

    return result.data[0]


@router.put("/{grant_id}", response_model=dict)
async def update_grant(
    grant_id: UUID,
    grant: GrantCreate,
    user: dict = Depends(require_auth),
):
    """Update a grant."""
    db = get_db()

    # Verify grant exists
    existing = db.table("grants").select("id").eq("id", str(grant_id)).execute()
    if not existing.data:
        raise HTTPException(status_code=404, detail="Grant not found")

    grant_data = grant.model_dump(exclude_none=True)

    # Convert date to string if present
    if "deadline" in grant_data and grant_data["deadline"]:
        grant_data["deadline"] = grant_data["deadline"].isoformat()

    result = db.table("grants").update(grant_data).eq("id", str(grant_id)).execute()

    if not result.data:
        raise HTTPException(status_code=500, detail="Failed to update grant")

    return result.data[0]


@router.delete("/{grant_id}")
async def delete_grant(
    grant_id: UUID,
    user: dict = Depends(require_auth),
):
    """Delete a grant."""
    db = get_db()

    # Verify grant exists
    existing = db.table("grants").select("id").eq("id", str(grant_id)).execute()
    if not existing.data:
        raise HTTPException(status_code=404, detail="Grant not found")

    db.table("grants").delete().eq("id", str(grant_id)).execute()

    return {"message": "Grant deleted successfully"}


@router.get("/{grant_id}/matches")
async def get_grant_matches(grant_id: UUID):
    """Get organizations that match this grant."""
    db = get_db()

    # Get grant matches with organization details
    result = db.table("grant_matches").select(
        "*, organizations(id, name, mission, focus_areas)"
    ).eq("grant_id", str(grant_id)).order("match_score", desc=True).execute()

    return {
        "grant_id": str(grant_id),
        "matches": result.data if result.data else [],
    }


@router.post("/match/{org_id}")
async def match_grants_for_organization(
    org_id: UUID,
    limit: int = Query(10, ge=1, le=50),
):
    """Find matching grants for an organization using AI scoring."""
    db = get_db()

    # Get organization
    org_result = db.table("organizations").select("*").eq("id", str(org_id)).execute()
    if not org_result.data:
        raise HTTPException(status_code=404, detail="Organization not found")

    org = org_result.data[0]

    # Get open grants
    grants_result = db.table("grants").select("*").eq("status", "open").execute()

    if not grants_result.data:
        return {
            "organization_id": str(org_id),
            "matches": [],
            "message": "No open grants available for matching",
        }

    # Simple scoring based on focus area overlap
    matches = []
    org_focus_areas = set(org.get("focus_areas") or [])

    for grant in grants_result.data:
        grant_focus_areas = set(grant.get("focus_areas") or [])

        # Calculate simple overlap score
        if org_focus_areas and grant_focus_areas:
            overlap = len(org_focus_areas & grant_focus_areas)
            mission_score = (overlap / max(len(org_focus_areas), len(grant_focus_areas))) * 100
        else:
            mission_score = 50  # Default score if no focus areas defined

        matches.append({
            "grant_id": grant["id"],
            "grant_title": grant["title"],
            "source_name": grant["source_name"],
            "deadline": grant["deadline"],
            "funding_amount_max": grant["funding_amount_max"],
            "match_score": round(mission_score, 2),
            "match_reasons": ["Focus area alignment"] if mission_score > 50 else ["General eligibility"],
        })

    # Sort by score and limit
    matches.sort(key=lambda x: x["match_score"], reverse=True)
    matches = matches[:limit]

    return {
        "organization_id": str(org_id),
        "matches": matches,
    }
