"""
Executives API endpoints.
"""
from typing import List, Dict, Any
from fastapi import APIRouter, HTTPException, status, BackgroundTasks
from app.core.supabase import get_supabase
from app.core.logging import logger
from app.services.voice_profile_service import VoiceProfileService
from app.services.scraping_jobs import scrape_executive_posts_background
from app.models.schemas import (
    ExecutiveCreate,
    ExecutiveUpdate,
    ExecutiveResponse,
    ErrorResponse
)

router = APIRouter(prefix="/executives", tags=["executives"])


@router.post(
    "",
    response_model=ExecutiveResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def create_executive(
    executive: ExecutiveCreate
) -> ExecutiveResponse:
    """
    Create a new executive for a project.

    Args:
        executive: Executive creation data

    Returns:
        ExecutiveResponse: Created executive data
    """
    try:
        supabase = get_supabase()

        # Verify project exists
        project_result = supabase.table("projects")\
            .select("id")\
            .eq("id", executive.project_id)\
            .execute()

        if not project_result.data or len(project_result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Project not found or access denied"
            )

        # Create executive
        executive_data = {
            "project_id": executive.project_id,
            "name": executive.name,
            "title": executive.title,
            "linkedin_url": executive.linkedin_url,
            "twitter_url": executive.twitter_url,
            "bio": executive.bio
        }

        result = supabase.table("executives").insert(executive_data).execute()

        if not result.data or len(result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create executive"
            )

        created_executive = result.data[0]
        logger.info(
            f"Created executive: {created_executive['name']}",
            extra={
                "project_id": str(executive.project_id),
                "executive_id": created_executive["id"]
            }
        )

        return ExecutiveResponse(**created_executive)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating executive: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create executive"
        )


@router.get(
    "/{executive_id}",
    response_model=ExecutiveResponse,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def get_executive(
    executive_id: int
) -> ExecutiveResponse:
    """
    Get a specific executive by ID.

    Args:
        executive_id: int of the executive

    Returns:
        ExecutiveResponse: Executive data
    """
    try:
        supabase = get_supabase()

        # Get executive
        result = supabase.table("executives")\
            .select("*")\
            .eq("id", executive_id)\
            .execute()

        if not result.data or len(result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Executive not found"
            )

        executive_data = result.data[0]

        return ExecutiveResponse(**executive_data)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting executive: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve executive"
        )


@router.get(
    "/project/{project_id}",
    response_model=List[ExecutiveResponse],
    responses={
        403: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def list_executives_by_project(
    project_id: int
) -> List[ExecutiveResponse]:
    """
    Get all executives for a specific project.

    Args:
        project_id: int of the project

    Returns:
        List[ExecutiveResponse]: List of executives
    """
    try:
        supabase = get_supabase()

        # Verify project exists
        project_result = supabase.table("projects")\
            .select("id")\
            .eq("id", project_id)\
            .execute()

        if not project_result.data or len(project_result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Project not found or access denied"
            )

        # Get executives
        result = supabase.table("executives")\
            .select("*")\
            .eq("project_id", project_id)\
            .order("created_at", desc=True)\
            .execute()

        executives = result.data or []

        logger.info(
            f"Retrieved {len(executives)} executives for project",
            extra={
                "project_id": str(project_id)
            }
        )

        return [ExecutiveResponse(**exec) for exec in executives]

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error listing executives: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve executives"
        )


@router.patch(
    "/{executive_id}",
    response_model=ExecutiveResponse,
    responses={
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def update_executive(
    executive_id: int,
    executive_update: ExecutiveUpdate
) -> ExecutiveResponse:
    """
    Update an executive.

    Args:
        executive_id: int of the executive
        executive_update: Fields to update

    Returns:
        ExecutiveResponse: Updated executive data
    """
    try:
        supabase = get_supabase()

        # Verify executive exists
        check_result = supabase.table("executives")\
            .select("id")\
            .eq("id", executive_id)\
            .execute()

        if not check_result.data or len(check_result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Executive not found"
            )

        # Build update dict
        update_data = {}
        if executive_update.name is not None:
            update_data["name"] = executive_update.name
        if executive_update.title is not None:
            update_data["title"] = executive_update.title
        if executive_update.linkedin_url is not None:
            update_data["linkedin_url"] = executive_update.linkedin_url
        if executive_update.twitter_url is not None:
            update_data["twitter_url"] = executive_update.twitter_url
        if executive_update.bio is not None:
            update_data["bio"] = executive_update.bio

        if not update_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No fields to update"
            )

        # Update executive
        result = supabase.table("executives")\
            .update(update_data)\
            .eq("id", executive_id)\
            .execute()

        if not result.data or len(result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Executive not found"
            )

        updated_executive = result.data[0]
        logger.info(
            f"Updated executive: {updated_executive['name']}",
            extra={
                "executive_id": str(executive_id)
            }
        )

        return ExecutiveResponse(**updated_executive)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating executive: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update executive"
        )


@router.delete(
    "/{executive_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def delete_executive(
    executive_id: int
) -> None:
    """
    Delete an executive (cascade deletes posts).

    Args:
        executive_id: int of the executive
    """
    try:
        supabase = get_supabase()

        # Verify executive exists
        check_result = supabase.table("executives")\
            .select("id")\
            .eq("id", executive_id)\
            .execute()

        if not check_result.data or len(check_result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Executive not found"
            )

        # Delete executive
        result = supabase.table("executives")\
            .delete()\
            .eq("id", executive_id)\
            .execute()

        if not result.data or len(result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Executive not found"
            )

        logger.info(
            f"Deleted executive",
            extra={
                "executive_id": str(executive_id)
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting executive: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete executive"
        )


@router.get(
    "/{executive_id}/scraping-status",
    response_model=Dict[str, Any],
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def get_scraping_status(
    executive_id: int
) -> Dict[str, Any]:
    """
    Get the LinkedIn scraping status for an executive.

    Returns current scraping status, posts scraped count, last scrape time, and any errors.

    Args:
        executive_id: ID of the executive

    Returns:
        Dict containing scraping status information
    """
    try:
        supabase = get_supabase()

        # Get executive with scraping fields
        result = supabase.table("executives")\
            .select("id, name, scraping_status, scraping_error, posts_scraped_count, last_scraped_at")\
            .eq("id", executive_id)\
            .execute()

        if not result.data or len(result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Executive not found"
            )

        executive = result.data[0]

        return {
            "executive_id": executive["id"],
            "executive_name": executive["name"],
            "scraping_status": executive.get("scraping_status"),
            "posts_scraped_count": executive.get("posts_scraped_count", 0),
            "last_scraped_at": executive.get("last_scraped_at"),
            "error": executive.get("scraping_error")
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting scraping status: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get scraping status"
        )


@router.post(
    "/{executive_id}/scrape",
    response_model=Dict[str, Any],
    responses={
        400: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def trigger_scrape(
    executive_id: int,
    background_tasks: BackgroundTasks
) -> Dict[str, Any]:
    """
    Manually trigger LinkedIn post scraping for an executive.

    This starts a background job to scrape the executive's LinkedIn posts.
    The scraping runs asynchronously - use the /scraping-status endpoint to check progress.

    Args:
        executive_id: ID of the executive
        background_tasks: FastAPI background tasks

    Returns:
        Dict containing confirmation message and status
    """
    try:
        supabase = get_supabase()

        # Verify executive exists and has LinkedIn URL
        result = supabase.table("executives")\
            .select("id, name, linkedin_url")\
            .eq("id", executive_id)\
            .execute()

        if not result.data or len(result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Executive not found"
            )

        executive = result.data[0]

        if not executive.get("linkedin_url"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Executive has no LinkedIn URL. Please add a LinkedIn URL first."
            )

        # Trigger scraping job in background
        background_tasks.add_task(scrape_executive_posts_background, executive_id)

        logger.info(
            f"Triggered manual scrape for executive: {executive['name']}",
            extra={"executive_id": executive_id}
        )

        return {
            "message": "Scraping started successfully",
            "executive_id": executive_id,
            "executive_name": executive["name"],
            "status": "pending"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error triggering scrape: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to start scraping"
        )


@router.post(
    "/{executive_id}/voice-profile/regenerate",
    response_model=Dict[str, Any],
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def regenerate_voice_profile(
    executive_id: int
) -> Dict[str, Any]:
    """
    Regenerate voice profile for an executive.

    This will analyze the executive's sample posts and create a new
    detailed voice profile that will be used for content generation.

    Args:
        executive_id: ID of the executive

    Returns:
        Dict containing the new voice profile and metadata
    """
    try:
        supabase = get_supabase()

        # Verify executive exists
        check_result = supabase.table("executives")\
            .select("id, name")\
            .eq("id", executive_id)\
            .execute()

        if not check_result.data or len(check_result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Executive not found"
            )

        # Check if executive has sample posts
        posts_result = supabase.table("executive_posts")\
            .select("id")\
            .eq("executive_id", executive_id)\
            .execute()

        if not posts_result.data or len(posts_result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Executive has no sample posts. Add at least 3-5 sample posts before generating voice profile."
            )

        sample_count = len(posts_result.data)
        if sample_count < 3:
            logger.warning(
                f"Executive has only {sample_count} sample posts. Recommend at least 3-5 for best results.",
                extra={"executive_id": executive_id}
            )

        # Regenerate voice profile
        voice_service = VoiceProfileService()
        profile_data = await voice_service.regenerate_profile(executive_id)

        logger.info(
            f"Regenerated voice profile for executive",
            extra={
                "executive_id": executive_id,
                "sample_count": sample_count
            }
        )

        return {
            "message": "Voice profile regenerated successfully",
            "executive_id": executive_id,
            "sample_posts_analyzed": profile_data.get("sample_count", sample_count),
            "voice_profile": profile_data.get("profile", {}),
            "cost_tokens": profile_data.get("usage", {})
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error regenerating voice profile: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to regenerate voice profile"
        )
