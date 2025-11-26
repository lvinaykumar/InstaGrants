"""Supabase client for database operations."""

from functools import lru_cache

from supabase import create_client, Client

from instagrants.config import get_settings


@lru_cache
def get_supabase_client() -> Client:
    """Get cached Supabase client instance."""
    settings = get_settings()

    if not settings.supabase_url or not settings.supabase_anon_key:
        raise ValueError(
            "Supabase credentials not configured. "
            "Set SUPABASE_URL and SUPABASE_ANON_KEY in .env"
        )

    return create_client(settings.supabase_url, settings.supabase_anon_key)


def get_admin_client() -> Client:
    """Get Supabase client with service role key for admin operations."""
    settings = get_settings()

    if not settings.supabase_url or not settings.supabase_service_role_key:
        raise ValueError(
            "Supabase admin credentials not configured. "
            "Set SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY in .env"
        )

    return create_client(settings.supabase_url, settings.supabase_service_role_key)
