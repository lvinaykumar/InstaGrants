"""Proposal API routes."""

from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Depends, Body
from pydantic import BaseModel

from instagrants.db.models import Proposal, ProposalCreate, ProposalSection
from instagrants.db.client import get_admin_client
from instagrants.api.routes.auth import require_auth

router = APIRouter()


def get_db():
    """Get Supabase client for database operations."""
    return get_admin_client()


# Dewlyn 8-section methodology
PROPOSAL_SECTIONS = [
    ProposalSection(
        name="abstract",
        title="Abstract / Executive Summary",
        description="A concise overview of your entire proposal (usually 1 page)",
        order=1,
    ),
    ProposalSection(
        name="statement_of_need",
        title="Statement of Need",
        description="Research-backed problem definition with statistics and evidence",
        order=2,
    ),
    ProposalSection(
        name="organization_history",
        title="Organization History",
        description="Your track record, credibility, and relevant experience",
        order=3,
    ),
    ProposalSection(
        name="program_description",
        title="Program Description",
        description="Methodology, activities, target population, and timeline",
        order=4,
    ),
    ProposalSection(
        name="goals_objectives",
        title="Goals & Objectives",
        description="SMART goals with measurable outcomes and metrics",
        order=5,
    ),
    ProposalSection(
        name="evaluation_plan",
        title="Evaluation Plan",
        description="How you will measure success and report outcomes",
        order=6,
    ),
    ProposalSection(
        name="budget",
        title="Budget",
        description="Detailed financial breakdown with justification",
        order=7,
    ),
    ProposalSection(
        name="sustainability",
        title="Sustainability Plan",
        description="Long-term funding strategy and program continuation",
        order=8,
    ),
]


class SectionUpdate(BaseModel):
    content: str


@router.get("/sections", response_model=list[ProposalSection])
async def get_proposal_sections():
    """Get the 8 standard proposal sections (Dewlyn methodology)."""
    return PROPOSAL_SECTIONS


@router.get("/", response_model=list[dict])
async def list_proposals(
    organization_id: Optional[UUID] = Query(None),
    status: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
):
    """List proposals (paginated with filters)."""
    db = get_db()

    query = db.table("proposals").select("*")

    if organization_id:
        query = query.eq("organization_id", str(organization_id))
    if status:
        query = query.eq("status", status)

    result = query.range(skip, skip + limit - 1).order("updated_at", desc=True).execute()
    return result.data if result.data else []


@router.post("/", response_model=dict)
async def create_proposal(
    proposal: ProposalCreate,
    user: dict = Depends(require_auth),
):
    """Create a new proposal."""
    db = get_db()

    proposal_data = proposal.model_dump(exclude_none=True)
    proposal_data["created_by"] = user["id"]

    # Convert dates to strings if present
    if "project_start_date" in proposal_data and proposal_data["project_start_date"]:
        proposal_data["project_start_date"] = proposal_data["project_start_date"].isoformat()
    if "project_end_date" in proposal_data and proposal_data["project_end_date"]:
        proposal_data["project_end_date"] = proposal_data["project_end_date"].isoformat()

    result = db.table("proposals").insert(proposal_data).execute()

    if not result.data:
        raise HTTPException(status_code=500, detail="Failed to create proposal")

    return result.data[0]


@router.get("/{proposal_id}", response_model=dict)
async def get_proposal(proposal_id: UUID):
    """Get a proposal by ID."""
    db = get_db()
    result = db.table("proposals").select("*").eq("id", str(proposal_id)).execute()

    if not result.data:
        raise HTTPException(status_code=404, detail="Proposal not found")

    return result.data[0]


@router.put("/{proposal_id}", response_model=dict)
async def update_proposal(
    proposal_id: UUID,
    proposal: ProposalCreate,
    user: dict = Depends(require_auth),
):
    """Update a proposal."""
    db = get_db()

    # Verify proposal exists
    existing = db.table("proposals").select("id").eq("id", str(proposal_id)).execute()
    if not existing.data:
        raise HTTPException(status_code=404, detail="Proposal not found")

    proposal_data = proposal.model_dump(exclude_none=True)

    # Convert dates to strings if present
    if "project_start_date" in proposal_data and proposal_data["project_start_date"]:
        proposal_data["project_start_date"] = proposal_data["project_start_date"].isoformat()
    if "project_end_date" in proposal_data and proposal_data["project_end_date"]:
        proposal_data["project_end_date"] = proposal_data["project_end_date"].isoformat()

    result = db.table("proposals").update(proposal_data).eq("id", str(proposal_id)).execute()

    if not result.data:
        raise HTTPException(status_code=500, detail="Failed to update proposal")

    return result.data[0]


@router.delete("/{proposal_id}")
async def delete_proposal(
    proposal_id: UUID,
    user: dict = Depends(require_auth),
):
    """Delete a proposal."""
    db = get_db()

    # Verify proposal exists
    existing = db.table("proposals").select("id").eq("id", str(proposal_id)).execute()
    if not existing.data:
        raise HTTPException(status_code=404, detail="Proposal not found")

    db.table("proposals").delete().eq("id", str(proposal_id)).execute()

    return {"message": "Proposal deleted successfully"}


@router.put("/{proposal_id}/section/{section_name}")
async def update_proposal_section(
    proposal_id: UUID,
    section_name: str,
    section_update: SectionUpdate,
    user: dict = Depends(require_auth),
):
    """Update a specific section of a proposal."""
    valid_sections = [s.name for s in PROPOSAL_SECTIONS]
    if section_name not in valid_sections:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid section name. Valid sections: {valid_sections}",
        )

    db = get_db()

    # Get current proposal
    existing = db.table("proposals").select("*").eq("id", str(proposal_id)).execute()
    if not existing.data:
        raise HTTPException(status_code=404, detail="Proposal not found")

    # Map section name to database column
    column_name = f"section_{section_name}"

    # Update the specific section
    update_data = {column_name: section_update.content}
    result = db.table("proposals").update(update_data).eq("id", str(proposal_id)).execute()

    if not result.data:
        raise HTTPException(status_code=500, detail="Failed to update section")

    return {
        "message": f"Section '{section_name}' updated successfully",
        "proposal_id": str(proposal_id),
        "section": section_name,
    }


@router.post("/{proposal_id}/submit")
async def submit_proposal(
    proposal_id: UUID,
    user: dict = Depends(require_auth),
):
    """Submit a proposal for review."""
    db = get_db()

    # Get proposal
    existing = db.table("proposals").select("*").eq("id", str(proposal_id)).execute()
    if not existing.data:
        raise HTTPException(status_code=404, detail="Proposal not found")

    proposal = existing.data[0]

    # Check if already submitted
    if proposal["status"] != "draft":
        raise HTTPException(
            status_code=400,
            detail=f"Proposal is already in '{proposal['status']}' status",
        )

    # Update status to submitted
    result = db.table("proposals").update({
        "status": "submitted",
        "submitted_at": datetime.now(timezone.utc).isoformat(),
    }).eq("id", str(proposal_id)).execute()

    if not result.data:
        raise HTTPException(status_code=500, detail="Failed to submit proposal")

    return {
        "message": "Proposal submitted successfully",
        "proposal_id": str(proposal_id),
        "status": "submitted",
        "submitted_at": result.data[0]["submitted_at"],
    }


@router.get("/{proposal_id}/versions")
async def get_proposal_versions(proposal_id: UUID):
    """Get version history for a proposal."""
    db = get_db()

    result = db.table("proposal_versions").select("*").eq(
        "proposal_id", str(proposal_id)
    ).order("version_number", desc=True).execute()

    return {
        "proposal_id": str(proposal_id),
        "versions": result.data if result.data else [],
    }


@router.get("/{proposal_id}/export")
async def export_proposal(proposal_id: UUID, format: str = Query("pdf")):
    """Export proposal to PDF or Word document."""
    if format not in ["pdf", "docx"]:
        raise HTTPException(status_code=400, detail="Format must be 'pdf' or 'docx'")

    db = get_db()

    # Get proposal
    existing = db.table("proposals").select("*").eq("id", str(proposal_id)).execute()
    if not existing.data:
        raise HTTPException(status_code=404, detail="Proposal not found")

    # TODO: Implement export with document generation library
    raise HTTPException(
        status_code=501,
        detail="Export functionality coming soon. Use the API to retrieve proposal content.",
    )
