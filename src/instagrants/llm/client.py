"""OpenAI client for grant writing AI."""

from functools import lru_cache

from openai import OpenAI

from instagrants.config import get_settings


@lru_cache
def get_openai_client() -> OpenAI:
    """Get cached OpenAI client instance."""
    settings = get_settings()
    return OpenAI(api_key=settings.openai_api_key)


async def generate_completion(
    prompt: str,
    system_prompt: str = "You are an expert grant writer with 25+ years of experience helping nonprofits secure funding.",
    model: str | None = None,
    temperature: float = 0.7,
    max_tokens: int = 2000,
) -> str:
    """Generate a completion using OpenAI.

    Args:
        prompt: The user prompt/question
        system_prompt: System instructions for the AI
        model: Model to use (defaults to settings.llm_model)
        temperature: Sampling temperature (0-2)
        max_tokens: Maximum tokens in response

    Returns:
        Generated text response
    """
    settings = get_settings()
    client = get_openai_client()

    response = client.chat.completions.create(
        model=model or settings.llm_model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
        temperature=temperature,
        max_tokens=max_tokens,
    )

    return response.choices[0].message.content or ""
