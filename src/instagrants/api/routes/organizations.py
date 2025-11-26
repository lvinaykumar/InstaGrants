"""Organization API routes."""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Depends

from instagrants.db.models import Organization, OrganizationCreate
from instagrants.db.client import get_admin_client
from instagrants.api.routes.auth import require_auth

router = APIRouter()


def get_db():
    """Get Supabase client for database operations."""
    return get_admin_client()


@router.get("/", response_model=list[dict])
async def list_organizations(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
):
    """List all organizations (paginated)."""
    db = get_db()
    result = db.table("organizations").select("*").range(skip, skip + limit - 1).execute()
    return result.data if result.data else []


@router.post("/", response_model=dict)
async def create_organization(
    org: OrganizationCreate,
    user: dict = Depends(require_auth),
):
    """Create a new organization."""
    db = get_db()

    org_data = org.model_dump(exclude_none=True)
    result = db.table("organizations").insert(org_data).execute()

    if not result.data:
        raise HTTPException(status_code=500, detail="Failed to create organization")

    new_org = result.data[0]

    # Link user to organization
    db.table("users").update({"organization_id": new_org["id"]}).eq("id", user["id"]).execute()

    return new_org


@router.get("/{org_id}", response_model=dict)
async def get_organization(org_id: UUID):
    """Get an organization by ID."""
    db = get_db()
    result = db.table("organizations").select("*").eq("id", str(org_id)).execute()

    if not result.data:
        raise HTTPException(status_code=404, detail="Organization not found")

    return result.data[0]


@router.put("/{org_id}", response_model=dict)
async def update_organization(
    org_id: UUID,
    org: OrganizationCreate,
    user: dict = Depends(require_auth),
):
    """Update an organization."""
    db = get_db()

    # Verify organization exists
    existing = db.table("organizations").select("id").eq("id", str(org_id)).execute()
    if not existing.data:
        raise HTTPException(status_code=404, detail="Organization not found")

    org_data = org.model_dump(exclude_none=True)
    result = db.table("organizations").update(org_data).eq("id", str(org_id)).execute()

    if not result.data:
        raise HTTPException(status_code=500, detail="Failed to update organization")

    return result.data[0]


@router.delete("/{org_id}")
async def delete_organization(
    org_id: UUID,
    user: dict = Depends(require_auth),
):
    """Delete an organization."""
    db = get_db()

    # Verify organization exists
    existing = db.table("organizations").select("id").eq("id", str(org_id)).execute()
    if not existing.data:
        raise HTTPException(status_code=404, detail="Organization not found")

    db.table("organizations").delete().eq("id", str(org_id)).execute()

    return {"message": "Organization deleted successfully"}


@router.get("/{org_id}/readiness")
async def get_grant_readiness(org_id: UUID):
    """Get grant readiness score for an organization."""
    db = get_db()

    # Get organization
    org_result = db.table("organizations").select("*").eq("id", str(org_id)).execute()
    if not org_result.data:
        raise HTTPException(status_code=404, detail="Organization not found")

    org = org_result.data[0]

    # Get documents for this organization
    docs_result = db.table("documents").select("document_type").eq("organization_id", str(org_id)).execute()
    uploaded_doc_types = [d["document_type"] for d in docs_result.data] if docs_result.data else []

    # Calculate readiness checklist
    checklist = [
        {
            "item": "501(c)(3) status",
            "complete": org.get("organization_type") == "501c3" or "irs_determination" in uploaded_doc_types,
            "weight": 15,
        },
        {
            "item": "Mission statement",
            "complete": bool(org.get("mission")),
            "weight": 10,
        },
        {
            "item": "Board of directors",
            "complete": "board_roster" in uploaded_doc_types,
            "weight": 10,
        },
        {
            "item": "Financial statements",
            "complete": "financials" in uploaded_doc_types,
            "weight": 15,
        },
        {
            "item": "Annual report",
            "complete": "annual_report" in uploaded_doc_types,
            "weight": 10,
        },
        {
            "item": "Program descriptions",
            "complete": bool(org.get("focus_areas")),
            "weight": 10,
        },
        {
            "item": "Outcome metrics",
            "complete": org.get("beneficiaries_served") is not None,
            "weight": 10,
        },
        {
            "item": "Budget information",
            "complete": org.get("annual_budget") is not None,
            "weight": 10,
        },
        {
            "item": "Letter of determination",
            "complete": "irs_determination" in uploaded_doc_types,
            "weight": 10,
        },
    ]

    # Calculate overall score
    overall_score = sum(item["weight"] for item in checklist if item["complete"])

    return {
        "organization_id": str(org_id),
        "overall_score": overall_score,
        "checklist": checklist,
    }
