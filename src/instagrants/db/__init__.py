"""Database module for InstaGrants."""

from .client import get_supabase_client
from .models import Organization, User, Grant, Proposal, Document, GrantMatch

__all__ = [
    "get_supabase_client",
    "Organization",
    "User",
    "Grant",
    "Proposal",
    "Document",
    "GrantMatch",
]
