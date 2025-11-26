"""AI-powered generation routes."""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, HTTPException, Query, Depends
from pydantic import BaseModel

from instagrants.config import get_settings
from instagrants.llm.client import generate_completion
from instagrants.api.routes.auth import require_auth
from instagrants.subscriptions import (
    require_ai_generation_limit,
    track_ai_usage,
)

router = APIRouter()

settings = get_settings()


class GenerateRequest(BaseModel):
    """Request model for AI generation."""
    organization_id: Optional[UUID] = None
    grant_id: Optional[UUID] = None
    section_name: str
    context: Optional[str] = None
    instructions: Optional[str] = None


class GenerateResponse(BaseModel):
    """Response model for AI generation."""
    section_name: str
    content: str
    model: str
    tokens_used: Optional[int] = None


# System prompts for each section
SECTION_PROMPTS = {
    "abstract": """You are an expert grant writer. Write a compelling executive summary/abstract for a grant proposal.
The abstract should:
- Be 1 page or less (250-300 words)
- Summarize the problem, solution, organization, and expected outcomes
- Hook the reader immediately
- Include the funding amount requested""",

    "statement_of_need": """You are an expert grant writer. Write a compelling Statement of Need section.
This section should:
- Define the problem clearly with current statistics
- Use research and data to support claims
- Show the gap between current state and desired state
- Connect to the funder's priorities
- Be emotionally compelling while factually accurate""",

    "organization_history": """You are an expert grant writer. Write an Organization History section.
This section should:
- Highlight relevant experience and track record
- Include key accomplishments and outcomes
- Demonstrate capacity to execute the proposed program
- Mention key partnerships and collaborations
- Build credibility and trust""",

    "program_description": """You are an expert grant writer. Write a Program Description section.
This section should:
- Clearly describe activities and methodology
- Define the target population
- Include a realistic timeline
- Explain staffing and resources
- Show how the program addresses the need""",

    "goals_objectives": """You are an expert grant writer. Write Goals & Objectives using SMART criteria.
Each objective should be:
- Specific: What exactly will be accomplished?
- Measurable: How will you measure success?
- Achievable: Is this realistic?
- Relevant: Does it address the need?
- Time-bound: When will it be achieved?
Include 2-3 goals with 3-4 objectives each.""",

    "evaluation_plan": """You are an expert grant writer. Write an Evaluation Plan section.
This section should:
- Define process and outcome metrics
- Explain data collection methods
- Include timeline for evaluation activities
- Describe how findings will be used
- Address both quantitative and qualitative measures""",

    "budget": """You are an expert grant writer. Help create a budget justification.
The budget should:
- Be detailed and realistic
- Include personnel, supplies, equipment, travel
- Provide narrative justification for each line item
- Show cost-effectiveness
- Align with program activities""",

    "sustainability": """You are an expert grant writer. Write a Sustainability Plan section.
This section should:
- Describe long-term funding strategy
- Identify diverse revenue sources
- Show organizational commitment
- Include timeline for sustainability
- Address program continuation after grant ends""",
}


@router.post("/generate", response_model=GenerateResponse)
async def generate_section(
    request: GenerateRequest,
    user: dict = Depends(require_auth),
    _limit_check: None = Depends(require_ai_generation_limit),
):
    """Generate content for a proposal section using AI.

    Requires authentication and checks AI generation limit.
    """
    if request.section_name not in SECTION_PROMPTS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid section. Valid sections: {list(SECTION_PROMPTS.keys())}",
        )

    if not settings.openai_api_key:
        raise HTTPException(
            status_code=503,
            detail="OpenAI API not configured. Set OPENAI_API_KEY in .env",
        )

    system_prompt = SECTION_PROMPTS[request.section_name]

    # Build user prompt with context
    user_prompt = f"Generate the {request.section_name.replace('_', ' ')} section for a grant proposal."

    if request.context:
        user_prompt += f"\n\nOrganization/Project Context:\n{request.context}"

    if request.instructions:
        user_prompt += f"\n\nAdditional Instructions:\n{request.instructions}"

    try:
        content = await generate_completion(
            prompt=user_prompt,
            system_prompt=system_prompt,
            temperature=0.7,
            max_tokens=2000,
        )

        # Track usage after successful generation
        org_id = user.get("organization_id")
        if org_id:
            await track_ai_usage(
                organization_id=org_id,
                user_id=user["id"],
                generation_type="proposal_section",
                section_name=request.section_name,
                model=settings.llm_model,
                # Token counts would come from the actual API response
                # For now using estimates based on content length
                prompt_tokens=len(user_prompt.split()) * 2,
                completion_tokens=len(content.split()) * 2,
            )

        return GenerateResponse(
            section_name=request.section_name,
            content=content,
            model=settings.llm_model,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI generation failed: {str(e)}")


@router.post("/improve")
async def improve_section(
    section_name: str,
    current_content: str,
    feedback: Optional[str] = None,
    user: dict = Depends(require_auth),
    _limit_check: None = Depends(require_ai_generation_limit),
):
    """Improve an existing section based on feedback.

    Requires authentication and checks AI generation limit.
    """
    if not settings.openai_api_key:
        raise HTTPException(
            status_code=503,
            detail="OpenAI API not configured",
        )

    system_prompt = """You are an expert grant writer and editor.
Improve the following grant proposal section while maintaining the original intent.
Focus on: clarity, impact, specificity, and funder alignment."""

    user_prompt = f"""Section: {section_name}

Current Content:
{current_content}

"""
    if feedback:
        user_prompt += f"Feedback to address:\n{feedback}\n\n"

    user_prompt += "Please provide an improved version of this section."

    try:
        content = await generate_completion(
            prompt=user_prompt,
            system_prompt=system_prompt,
            temperature=0.5,
            max_tokens=2000,
        )

        # Track usage
        org_id = user.get("organization_id")
        if org_id:
            await track_ai_usage(
                organization_id=org_id,
                user_id=user["id"],
                generation_type="section_improvement",
                section_name=section_name,
                model=settings.llm_model,
                prompt_tokens=len(user_prompt.split()) * 2,
                completion_tokens=len(content.split()) * 2,
            )

        return {
            "section_name": section_name,
            "improved_content": content,
            "model": settings.llm_model,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI improvement failed: {str(e)}")


@router.post("/keywords")
async def extract_keywords(
    mission: str,
    programs: Optional[str] = None,
    focus_areas: Optional[list[str]] = None,
    user: dict = Depends(require_auth),
    _limit_check: None = Depends(require_ai_generation_limit),
):
    """Extract grant-matching keywords from organization info.

    Requires authentication and checks AI generation limit.
    """
    if not settings.openai_api_key:
        raise HTTPException(status_code=503, detail="OpenAI API not configured")

    system_prompt = """You are an expert at matching nonprofits with grant opportunities.
Extract keywords that would help match this organization with relevant grants.
Return a JSON object with these categories:
- mission_keywords: Core mission-related terms
- program_keywords: Program and service terms
- population_keywords: Target population terms
- geographic_keywords: Location-related terms
- sector_keywords: Nonprofit sector terms"""

    user_prompt = f"Organization Mission:\n{mission}"
    if programs:
        user_prompt += f"\n\nPrograms:\n{programs}"
    if focus_areas:
        user_prompt += f"\n\nFocus Areas: {', '.join(focus_areas)}"

    try:
        content = await generate_completion(
            prompt=user_prompt,
            system_prompt=system_prompt,
            temperature=0.3,
            max_tokens=500,
        )

        # Track usage
        org_id = user.get("organization_id")
        if org_id:
            await track_ai_usage(
                organization_id=org_id,
                user_id=user["id"],
                generation_type="keyword_extraction",
                model=settings.llm_model,
                prompt_tokens=len(user_prompt.split()) * 2,
                completion_tokens=len(content.split()) * 2,
            )

        return {"keywords": content, "model": settings.llm_model}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Keyword extraction failed: {str(e)}")
