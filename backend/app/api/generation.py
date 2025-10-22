"""
Content Generation API endpoints.
"""
from typing import Any, Dict, List, Literal
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from app.core.supabase import get_supabase
from app.core.logging import logger
from app.services.orchestrator import ContentOrchestrator
from app.services.writer_agent_service import get_writer_agent


router = APIRouter(prefix="/generate", tags=["generation"])


class GenerationRequest(BaseModel):
    """Request model for content generation."""
    executive_id: int = Field(..., description="ID of the executive")
    topic: str = Field(..., min_length=5, max_length=500, description="Topic to write about")
    style_preset: str = Field(
        default="thought_leadership",
        description="Style preset: thought_leadership, story_telling, educational, provocative"
    )


class GenerationResponse(BaseModel):
    """Response model for content generation."""
    content: str = Field(..., description="Generated LinkedIn post content")
    hook: str = Field(..., description="First sentence/hook of the post")
    confidence_score: float = Field(..., description="Overall confidence score (0-1)")
    burstiness_score: float = Field(..., description="Sentence variety score")
    iterations: int = Field(..., description="Number of generation iterations")
    facts: List[Dict[str, Any]] = Field(..., description="Extracted facts and claims")
    sources: List[str] = Field(default=[], description="Research sources from Perplexity (URLs)")
    cost_usd: float = Field(..., description="Cost in USD")
    research_data: Dict[str, Any] = Field(..., description="Research insights")
    style_issues: List[str] = Field(..., description="Style validation issues")
    quality_metrics: Dict[str, Any] = Field(..., description="Quality metrics")


class WriterGenerationRequest(BaseModel):
    """Request model for writer agent content generation."""
    topic: str = Field(..., min_length=5, max_length=500, description="Topic to write about")
    length_preset: Literal["short", "medium", "long"] = Field(
        default="medium",
        description="Length control: short (50-100), medium (100-200), long (200-400) words"
    )
    platform: Literal["twitter", "linkedin", "substack", "medium"] = Field(
        default="linkedin",
        description="Target platform for the content"
    )


class WriterGenerationResponse(BaseModel):
    """Response model for writer agent generation."""
    content: str = Field(..., description="Generated content")
    original_content: str = Field(..., description="Content before AI filtering")
    platform: str = Field(..., description="Target platform")
    length_preset: str = Field(..., description="Length preset used")
    word_count: int = Field(..., description="Actual word count")
    word_target: str = Field(..., description="Target word range")
    within_bounds: bool = Field(..., description="Whether content meets word count constraints")
    ai_score: float = Field(..., description="AI-likeness score (0-1, lower is better)")
    detected_issues: List[str] = Field(..., description="AI patterns detected")
    issues_fixed: int = Field(..., description="Number of issues corrected")
    needs_manual_review: bool = Field(..., description="Whether manual review recommended")
    model: str = Field(..., description="Model used for generation")
    usage: Dict[str, int] = Field(..., description="Token usage")


@router.post(
    "",
    response_model=GenerationResponse,
    status_code=status.HTTP_200_OK,
    responses={
        404: {"description": "Executive not found"},
        500: {"description": "Generation failed"},
    }
)
async def generate_content(request: GenerationRequest) -> GenerationResponse:
    """
    Generate LinkedIn content using multi-agent AI pipeline.

    Uses RAG (sample posts) to match executive's voice.
    """
    try:
        logger.info(
            f"[API] Content generation request received",
            extra={
                "executive_id": str(request.executive_id),
                "topic": request.topic,
                "style_preset": request.style_preset,
            },
        )

        # Verify executive exists
        supabase = get_supabase()
        executive_result = supabase.table("executives")\
            .select("id, name")\
            .eq("id", request.executive_id)\
            .execute()

        if not executive_result.data or len(executive_result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Executive {request.executive_id} not found"
            )

        # Call orchestrator to generate content
        orchestrator = ContentOrchestrator()
        result = await orchestrator.generate_content(
            executive_id=request.executive_id,
            topic=request.topic,
            style_preset=request.style_preset,
        )

        # Map orchestrator result to API response
        response = GenerationResponse(
            content=result["content"],
            hook=result.get("hook", ""),
            confidence_score=result["confidence_score"],
            burstiness_score=result["quality_metrics"].get("burstiness_score", 0.0),
            iterations=result["iterations"],
            facts=result.get("facts", []),
            sources=result.get("sources", []),  # Include sources from Perplexity
            cost_usd=result["cost_summary"]["total_cost_usd"],
            research_data=result.get("research_data", {}),
            style_issues=result.get("style_issues", []),
            quality_metrics=result.get("quality_metrics", {}),
        )

        logger.info(
            "[API] Content generated successfully",
            extra={
                "confidence": result["confidence_score"],
                "iterations": result["iterations"],
                "cost_usd": result["cost_summary"]["total_cost_usd"],
            }
        )
        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[API] Content generation failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Content generation failed. Please try again later."
        )


@router.post(
    "/writer",
    response_model=WriterGenerationResponse,
    status_code=status.HTTP_200_OK,
    responses={
        400: {"description": "Invalid parameters"},
        500: {"description": "Generation failed"},
    }
)
async def generate_writer_content(request: WriterGenerationRequest) -> WriterGenerationResponse:
    """
    Generate platform-specific content with length control and AI pattern filtering.

    Features:
    - Length presets (short/medium/long) with automatic word count enforcement
    - Platform-specific writing styles (Twitter, LinkedIn, Substack, Medium)
    - AI pattern detection and removal for authentic-sounding content
    - Detailed metrics on AI-likeness and issues fixed

    Use the length_preset to control output size:
    - short: 50-100 words
    - medium: 100-200 words
    - long: 200-400 words
    """
    try:
        logger.info(
            "[API] Writer generation request received",
            extra={
                "topic": request.topic,
                "platform": request.platform,
                "length_preset": request.length_preset,
            },
        )

        # Get writer agent and generate content
        writer = get_writer_agent()
        result = writer.generate(
            topic=request.topic,
            length_preset=request.length_preset,
            platform=request.platform,
        )

        # Map result to API response
        response = WriterGenerationResponse(
            content=result["content"],
            original_content=result["original_content"],
            platform=result["platform"],
            length_preset=result["length_preset"],
            word_count=result["word_count"],
            word_target=result["word_target"],
            within_bounds=result["within_bounds"],
            ai_score=result["ai_score"],
            detected_issues=result["detected_issues"],
            issues_fixed=result["issues_fixed"],
            needs_manual_review=result["needs_manual_review"],
            model=result["model"],
            usage=result["usage"],
        )

        logger.info(
            "[API] Writer content generated successfully",
            extra={
                "platform": request.platform,
                "word_count": result["word_count"],
                "ai_score": result["ai_score"],
                "issues_fixed": result["issues_fixed"],
            }
        )

        return response

    except ValueError as e:
        logger.warning(f"[API] Invalid writer request: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"[API] Writer content generation failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Content generation failed. Please try again later."
        )
