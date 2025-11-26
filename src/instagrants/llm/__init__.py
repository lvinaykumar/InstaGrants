"""LLM integration module for grant writing AI."""

from .client import get_openai_client, generate_completion

__all__ = ["get_openai_client", "generate_completion"]
