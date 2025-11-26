"""Pydantic models for database entities."""

from datetime import date, datetime
from decimal import Decimal
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


class OrganizationBase(BaseModel):
    """Base organization model."""
    name: str
    ein: Optional[str] = None
    mission: Optional[str] = None
    website: Optional[str] = None
    address_street: Optional[str] = None
    address_city: Optional[str] = None
    address_state: Optional[str] = None
    address_zip: Optional[str] = None
    address_country: str = "USA"
    phone: Optional[str] = None
    founded_year: Optional[int] = None
    organization_type: Optional[str] = None
    focus_areas: list[str] = Field(default_factory=list)
    geographic_scope: Optional[str] = None
    annual_budget: Optional[Decimal] = None
    staff_count: Optional[int] = None
    volunteer_count: Optional[int] = None
    beneficiaries_served: Optional[int] = None


class OrganizationCreate(OrganizationBase):
    """Model for creating an organization."""
    pass


class Organization(OrganizationBase):
    """Full organization model with ID and timestamps."""
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserBase(BaseModel):
    """Base user model."""
    email: EmailStr
    name: Optional[str] = None
    avatar_url: Optional[str] = None
    role: str = "user"
    organization_id: Optional[UUID] = None


class UserCreate(UserBase):
    """Model for creating a user."""
    password: str


class User(UserBase):
    """Full user model."""
    id: UUID
    email_verified: bool = False
    last_login_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class GrantBase(BaseModel):
    """Base grant model."""
    source_type: str  # federal, state, private, corporate
    source_name: str
    title: str
    description: Optional[str] = None
    funding_amount_min: Optional[Decimal] = None
    funding_amount_max: Optional[Decimal] = None
    deadline: Optional[date] = None
    eligibility_criteria: Optional[str] = None
    focus_areas: list[str] = Field(default_factory=list)
    geographic_restrictions: list[str] = Field(default_factory=list)
    application_url: Optional[str] = None
    external_id: Optional[str] = None
    status: str = "open"
    metadata: dict = Field(default_factory=dict)


class GrantCreate(GrantBase):
    """Model for creating a grant."""
    pass


class Grant(GrantBase):
    """Full grant model."""
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class GrantMatchBase(BaseModel):
    """Base grant match model."""
    organization_id: UUID
    grant_id: UUID
    match_score: Optional[Decimal] = None
    mission_alignment_score: Optional[Decimal] = None
    capacity_score: Optional[Decimal] = None
    geographic_score: Optional[Decimal] = None
    match_reasons: list[str] = Field(default_factory=list)
    status: str = "suggested"
    notes: Optional[str] = None


class GrantMatchCreate(GrantMatchBase):
    """Model for creating a grant match."""
    pass


class GrantMatch(GrantMatchBase):
    """Full grant match model."""
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DocumentBase(BaseModel):
    """Base document model."""
    organization_id: UUID
    document_type: str  # irs_determination, bylaws, annual_report, financials, board_roster
    file_name: str
    file_path: str
    file_size: Optional[int] = None
    mime_type: Optional[str] = None
    extracted_text: Optional[str] = None
    metadata: dict = Field(default_factory=dict)


class DocumentCreate(DocumentBase):
    """Model for creating a document."""
    uploaded_by: Optional[UUID] = None


class Document(DocumentBase):
    """Full document model."""
    id: UUID
    uploaded_by: Optional[UUID] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ProposalBase(BaseModel):
    """Base proposal model."""
    organization_id: UUID
    grant_id: Optional[UUID] = None
    title: str
    status: str = "draft"

    # 8 Sections (Dewlyn methodology)
    section_abstract: Optional[str] = None
    section_statement_of_need: Optional[str] = None
    section_organization_history: Optional[str] = None
    section_program_description: Optional[str] = None
    section_goals_objectives: Optional[str] = None
    section_evaluation_plan: Optional[str] = None
    section_budget: dict = Field(default_factory=dict)
    section_sustainability: Optional[str] = None

    # Metadata
    requested_amount: Optional[Decimal] = None
    project_start_date: Optional[date] = None
    project_end_date: Optional[date] = None


class ProposalCreate(ProposalBase):
    """Model for creating a proposal."""
    created_by: Optional[UUID] = None


class Proposal(ProposalBase):
    """Full proposal model."""
    id: UUID
    created_by: Optional[UUID] = None
    submitted_at: Optional[datetime] = None
    funded_amount: Optional[Decimal] = None
    reviewer_notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ProposalSection(BaseModel):
    """Model for a single proposal section."""
    name: str
    title: str
    content: Optional[str] = None
    description: str
    order: int
