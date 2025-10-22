"""
Posts API endpoints.
"""
from typing import List
from uuid import UUID
from datetime import datetime, timedelta
from fastapi import APIRouter, HTTPException, status
from app.core.supabase import get_supabase
from app.core.logging import logger
from app.models.schemas import (
    GeneratedPostResponse,
    GeneratedPostCreate,
    GeneratedPostUpdate,
    ErrorResponse
)

router = APIRouter(prefix="/posts", tags=["posts"])


@router.post(
    "",
    response_model=GeneratedPostResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def create_post(
    post_data: GeneratedPostCreate
) -> GeneratedPostResponse:
    """
    Create a new generated post (publish).

    Args:
        post_data: Post data to create

    Returns:
        GeneratedPostResponse: Created post data
    """
    try:
        supabase = get_supabase()

        # Verify executive exists
        exec_result = supabase.table("executives")\
            .select("id")\
            .eq("id", post_data.executive_id)\
            .execute()

        if not exec_result.data or len(exec_result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Executive not found"
            )

        # Build insert data
        insert_data = {
            "executive_id": post_data.executive_id,
            "content": post_data.content,
            "status": post_data.status,
            "content_mode": "CREATE_FOR_YOU",  # Manual posts are CREATE_FOR_YOU mode
        }

        # Add optional fields
        if post_data.topic:
            insert_data["topic"] = post_data.topic
        if post_data.hook:
            insert_data["hook"] = post_data.hook
        if post_data.confidence_score is not None:
            insert_data["confidence_score"] = post_data.confidence_score
        if post_data.burstiness_score is not None:
            insert_data["burstiness_score"] = post_data.burstiness_score
        if post_data.research_data:
            insert_data["research_data"] = post_data.research_data
        if post_data.research_sources:
            insert_data["research_sources"] = post_data.research_sources
        if post_data.fact_check_results:
            insert_data["fact_check_results"] = post_data.fact_check_results
        if post_data.style_issues:
            insert_data["style_issues"] = post_data.style_issues
        if post_data.scheduled_for:
            insert_data["scheduled_for"] = post_data.scheduled_for.isoformat()

        # Insert post
        result = supabase.table("generated_posts")\
            .insert(insert_data)\
            .execute()

        if not result.data or len(result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create post"
            )

        created_post = result.data[0]
        logger.info(
            f"Created post",
            extra={
                "post_id": created_post.get("id"),
                "executive_id": post_data.executive_id,
                "status": post_data.status
            }
        )

        return GeneratedPostResponse(**created_post)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating post: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create post"
        )


@router.get(
    "/executive/{executive_id}",
    response_model=List[GeneratedPostResponse],
    responses={
        403: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def list_posts_by_executive(
    executive_id: int,
    status_filter: str = None,
    platform: str = None
) -> List[GeneratedPostResponse]:
    """
    Get all generated posts for a specific executive.

    Args:
        executive_id: ID of the executive
        status_filter: Optional filter by status (draft, queued, published)
        platform: Optional filter by platform (linkedin, twitter)

    Returns:
        List[GeneratedPostResponse]: List of generated posts
    """
    try:
        supabase = get_supabase()

        # Verify executive exists
        exec_result = supabase.table("executives")\
            .select("id")\
            .eq("id", executive_id)\
            .execute()

        if not exec_result.data or len(exec_result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Executive not found"
            )

        # Get posts
        query = supabase.table("generated_posts")\
            .select("*")\
            .eq("executive_id", executive_id)

        if status_filter:
            query = query.eq("status", status_filter)

        if platform:
            query = query.eq("platform", platform)

        result = query.order("created_at", desc=True).execute()

        posts = result.data or []

        logger.info(
            f"Retrieved {len(posts)} posts for executive",
            extra={
                "executive_id": executive_id,
                "platform": platform or "all",
                "status": status_filter or "all"
            }
        )

        return [GeneratedPostResponse(**post) for post in posts]

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error listing posts: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve posts"
        )


@router.get(
    "/executive/{executive_id}/calendar",
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def get_post_calendar(
    executive_id: int,
    days_ahead: int = 7,
    platform: str = None
):
    """
    Get a calendar view of scheduled posts for an executive.

    Shows posts scheduled for the PAST N days (backdated), grouped by platform and date.

    Args:
        executive_id: UUID of the executive
        days_ahead: Number of days to look back (default: 7)
        platform: Optional filter by platform

    Returns:
        Dict with calendar data grouped by date and platform
    """
    try:
        supabase = get_supabase()

        # Verify executive exists
        exec_result = supabase.table("executives")\
            .select("id")\
            .eq("id", executive_id)\
            .execute()

        if not exec_result.data or len(exec_result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Executive not found"
            )

        # Calculate date range - PAST dates from N days ago to now
        now = datetime.utcnow()
        past_date = now - timedelta(days=days_ahead)

        # Get scheduled posts in this window (past dates)
        query = supabase.table("generated_posts")\
            .select("*")\
            .eq("executive_id", executive_id)\
            .gte("scheduled_for", past_date.isoformat())\
            .lte("scheduled_for", now.isoformat())

        if platform:
            query = query.eq("platform", platform)

        result = query.order("scheduled_for").execute()

        posts = result.data or []

        # Group posts by date and platform
        calendar = {}
        for post in posts:
            scheduled_for = post.get("scheduled_for")
            if not scheduled_for:
                continue

            # Parse date (get just the date part)
            post_date = datetime.fromisoformat(scheduled_for.replace("Z", "+00:00")).date()
            date_str = post_date.isoformat()

            post_platform = post.get("platform", "linkedin")

            if date_str not in calendar:
                calendar[date_str] = {}

            if post_platform not in calendar[date_str]:
                calendar[date_str][post_platform] = []

            calendar[date_str][post_platform].append({
                "id": post.get("id"),
                "topic": post.get("topic"),
                "content": post.get("content"),
                "content_preview": post.get("content", "")[:100] + "..." if post.get("content") else "",
                "scheduled_for": scheduled_for,
                "status": post.get("status"),
                "confidence_score": post.get("confidence_score")
            })

        logger.info(
            f"Retrieved calendar for executive",
            extra={
                "executive_id": executive_id,
                "days_ahead": days_ahead,
                "platform": platform or "all",
                "total_posts": len(posts)
            }
        )

        return {
            "executive_id": executive_id,
            "start_date": past_date.date().isoformat(),
            "end_date": now.date().isoformat(),
            "days_ahead": days_ahead,
            "platform": platform or "all",
            "total_posts": len(posts),
            "calendar": calendar
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting post calendar: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve post calendar"
        )


@router.get(
    "/{post_id}",
    response_model=GeneratedPostResponse,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def get_post(
    post_id: UUID
) -> GeneratedPostResponse:
    """
    Get a specific generated post by ID.

    Args:
        post_id: UUID of the post

    Returns:
        GeneratedPostResponse: Post data
    """
    try:
        supabase = get_supabase()

        # Get post
        result = supabase.table("generated_posts")\
            .select("*")\
            .eq("id", str(post_id))\
            .execute()

        if not result.data or len(result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found"
            )

        post_data = result.data[0]

        return GeneratedPostResponse(**post_data)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting post: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve post"
        )


@router.patch(
    "/{post_id}",
    response_model=GeneratedPostResponse,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def update_post(
    post_id: UUID,
    post_update: GeneratedPostUpdate
) -> GeneratedPostResponse:
    """
    Update a generated post.

    Args:
        post_id: UUID of the post
        post_update: Fields to update

    Returns:
        GeneratedPostResponse: Updated post data
    """
    try:
        supabase = get_supabase()

        # Verify post exists
        check_result = supabase.table("generated_posts")\
            .select("id")\
            .eq("id", str(post_id))\
            .execute()

        if not check_result.data or len(check_result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found"
            )

        # Build update dict
        update_data = {}
        if post_update.topic is not None:
            update_data["topic"] = post_update.topic
        if post_update.content is not None:
            update_data["content"] = post_update.content
        if post_update.hook is not None:
            update_data["hook"] = post_update.hook
        if post_update.status is not None:
            update_data["status"] = post_update.status
        if post_update.confidence_score is not None:
            update_data["confidence_score"] = post_update.confidence_score
        if post_update.burstiness_score is not None:
            update_data["burstiness_score"] = post_update.burstiness_score
        if post_update.research_data is not None:
            update_data["research_data"] = post_update.research_data
        if post_update.fact_check_results is not None:
            update_data["fact_check_results"] = post_update.fact_check_results
        if post_update.style_issues is not None:
            update_data["style_issues"] = post_update.style_issues
        if post_update.scheduled_for is not None:
            update_data["scheduled_for"] = post_update.scheduled_for.isoformat()

        if not update_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No fields to update"
            )

        # Update post
        result = supabase.table("generated_posts")\
            .update(update_data)\
            .eq("id", str(post_id))\
            .execute()

        if not result.data or len(result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found"
            )

        updated_post = result.data[0]
        logger.info(
            f"Updated post",
            extra={
                "post_id": str(post_id)
            }
        )

        return GeneratedPostResponse(**updated_post)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating post: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update post"
        )


@router.delete(
    "/{post_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def delete_post(
    post_id: UUID
) -> None:
    """
    Delete a generated post.

    Args:
        post_id: UUID of the post
    """
    try:
        supabase = get_supabase()

        # Verify post exists
        check_result = supabase.table("generated_posts")\
            .select("id")\
            .eq("id", str(post_id))\
            .execute()

        if not check_result.data or len(check_result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found"
            )

        # Delete post
        result = supabase.table("generated_posts")\
            .delete()\
            .eq("id", str(post_id))\
            .execute()

        if not result.data or len(result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found"
            )

        logger.info(
            f"Deleted post",
            extra={
                "post_id": str(post_id)
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting post: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete post"
        )


@router.post(
    "/executive/{executive_id}/test-generate",
    status_code=status.HTTP_200_OK,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def test_generate_single_post(
    executive_id: int,
    platform: str = "linkedin"
) -> dict:
    """
    TEST ENDPOINT: Generate just 1 post quickly for testing.

    Args:
        executive_id: ID of the executive
        platform: Platform to generate for (default: linkedin)

    Returns:
        dict with generation result
    """
    from app.services.auto_generation_scheduler import AutoGenerationScheduler

    try:
        supabase = get_supabase()

        # Verify executive exists and get details
        exec_result = supabase.table("executives")\
            .select("id, name, project_id")\
            .eq("id", executive_id)\
            .execute()

        if not exec_result.data or len(exec_result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Executive not found"
            )

        executive = exec_result.data[0]
        executive_name = executive.get("name", "Unknown")
        project_id = executive.get("project_id")

        logger.info(
            f"[TestGenerate] Test generation for {executive_name}",
            extra={"executive_id": executive_id, "platform": platform}
        )

        # Initialize scheduler
        scheduler = AutoGenerationScheduler()

        # Generate just 1 post
        generated = await scheduler._generate_posts_for_executive(
            executive_id=executive_id,
            executive_name=executive_name,
            project_id=project_id,
            platform=platform,
            count=1  # ONLY 1 POST FOR TESTING
        )

        logger.info(
            f"[TestGenerate] Test generation complete for {executive_name}",
            extra={"executive_id": executive_id, "generated": generated}
        )

        return {
            "success": True,
            "executive_id": executive_id,
            "executive_name": executive_name,
            "platform": platform,
            "generated": generated,
            "message": f"Test: Generated {generated} post for {executive_name}"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[TestGenerate] Error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to test generate: {str(e)}"
        )


@router.post(
    "/executive/{executive_id}/refresh-posts",
    status_code=status.HTTP_200_OK,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def refresh_posts_for_executive(
    executive_id: int,
    clear_existing: bool = False
) -> dict:
    """
    Manually trigger post generation for an executive.

    Checks recent news and generates posts to fill 7-day window per platform (14 total).

    Args:
        executive_id: ID of the executive
        clear_existing: If True, archives old queued/draft posts before generating new ones

    Returns:
        dict with generation results
    """
    from app.services.auto_generation_scheduler import AutoGenerationScheduler

    try:
        supabase = get_supabase()

        # Verify executive exists and get details
        exec_result = supabase.table("executives")\
            .select("id, name, project_id, linkedin_url, twitter_url")\
            .eq("id", executive_id)\
            .execute()

        if not exec_result.data or len(exec_result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Executive not found"
            )

        executive = exec_result.data[0]
        executive_name = executive.get("name", "Unknown")
        project_id = executive.get("project_id")

        logger.info(
            f"[RefreshPosts] Manual refresh triggered for {executive_name}",
            extra={"executive_id": executive_id, "clear_existing": clear_existing}
        )

        # Clear existing queued/draft posts if requested
        if clear_existing:
            now = datetime.utcnow()
            past_date = now - timedelta(days=7)

            archive_result = supabase.table("generated_posts")\
                .update({"status": "archived"})\
                .eq("executive_id", executive_id)\
                .gte("scheduled_for", past_date.isoformat())\
                .lte("scheduled_for", now.isoformat())\
                .execute()

            archived_count = len(archive_result.data) if archive_result.data else 0
            logger.info(f"[RefreshPosts] Archived {archived_count} existing posts")

        # Initialize scheduler (reuse existing logic)
        scheduler = AutoGenerationScheduler()

        total_generated = 0
        platforms = ["linkedin", "twitter"]
        platform_results = {}

        for platform in platforms:
            # Check if executive has URL for this platform
            if platform == "linkedin" and not executive.get("linkedin_url"):
                logger.info(f"[RefreshPosts] Skipping LinkedIn (no URL)")
                platform_results[platform] = {"generated": 0, "reason": "no_url"}
                continue
            if platform == "twitter" and not executive.get("twitter_url"):
                logger.info(f"[RefreshPosts] Skipping Twitter (no URL)")
                platform_results[platform] = {"generated": 0, "reason": "no_url"}
                continue

            # Count existing queued posts
            queued_count = await scheduler._get_queued_posts_count(
                executive_id=executive_id,
                platform=platform,
                days_ahead=7
            )

            needed = 7 - queued_count

            logger.info(
                f"[RefreshPosts] {platform}: {queued_count}/7 queued, need {needed}",
                extra={"platform": platform, "queued": queued_count, "needed": needed}
            )

            if needed <= 0:
                platform_results[platform] = {"generated": 0, "reason": "buffer_full"}
                continue

            # Generate posts
            generated = await scheduler._generate_posts_for_executive(
                executive_id=executive_id,
                executive_name=executive_name,
                project_id=project_id,
                platform=platform,
                count=needed
            )

            total_generated += generated
            platform_results[platform] = {"generated": generated, "reason": "success"}

        logger.info(
            f"[RefreshPosts] Manual refresh complete for {executive_name}",
            extra={
                "executive_id": executive_id,
                "total_generated": total_generated,
                "platform_results": platform_results
            }
        )

        return {
            "success": True,
            "executive_id": executive_id,
            "executive_name": executive_name,
            "total_generated": total_generated,
            "platforms": platform_results,
            "message": f"Generated {total_generated} posts for {executive_name}"
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[RefreshPosts] Error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to refresh posts: {str(e)}"
        )
