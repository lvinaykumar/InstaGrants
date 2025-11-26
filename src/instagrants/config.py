"""Configuration settings loaded from .env file."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # OpenAI Configuration
    openai_api_key: str = ""
    llm_provider: str = "openai"
    llm_model: str = "gpt-4o-mini"

    # Embedding Configuration
    embedding_model: str = "openai/text-embedding-3-small"
    embedding_provider: str = "openai"
    embedding_dimensions: int = 1536

    # Slack Notifications
    slack_webhook_url: str = ""

    # Firecrawl API
    firecrawl_api_key: str = ""

    # Google APIs
    google_maps_api_key: str = ""
    google_places_api_key: str = ""

    # App Configuration
    node_env: str = "development"
    next_public_app_name: str = "InstaGrants"
    next_public_app_url: str = "http://localhost:3000"

    # Database (Supabase)
    supabase_url: str = ""
    supabase_anon_key: str = ""
    supabase_service_role_key: str = ""

    # Railway
    railway_api_token: str = ""

    # Stripe Billing
    stripe_secret_key: str = ""
    stripe_publishable_key: str = ""
    stripe_webhook_secret: str = ""


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
