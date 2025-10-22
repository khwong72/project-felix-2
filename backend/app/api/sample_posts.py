"""
Sample Posts API endpoints (for voice training).
"""
from typing import List
from datetime import date
from fastapi import APIRouter, HTTPException, status
from app.core.supabase import get_supabase
from app.core.logging import logger
from app.models.schemas import (
    ExecutivePostCreate,
    ExecutivePostResponse,
    ErrorResponse
)

router = APIRouter(prefix="/sample-posts", tags=["sample-posts"])


@router.post(
    "",
    response_model=ExecutivePostResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        403: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def create_sample_post(
    post: ExecutivePostCreate
) -> ExecutivePostResponse:
    """
    Create a new sample post for voice training.

    Args:
        post: Sample post creation data

    Returns:
        ExecutivePostResponse: Created sample post
    """
    try:
        supabase = get_supabase()

        # Verify executive exists
        exec_result = supabase.table("executives")\
            .select("id")\
            .eq("id", post.executive_id)\
            .execute()

        if not exec_result.data or len(exec_result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Executive not found"
            )

        # Create sample post
        post_data = {
            "executive_id": post.executive_id,
            "content": post.content,
            "platform": post.platform,
            "posted_date": post.posted_date.isoformat() if post.posted_date else None,
            "engagement_metrics": post.engagement_metrics
        }

        result = supabase.table("executive_posts").insert(post_data).execute()

        if not result.data or len(result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create sample post"
            )

        created_post = result.data[0]
        logger.info(
            f"Created sample post for voice training",
            extra={
                "executive_id": str(post.executive_id),
                "post_id": created_post["id"]
            }
        )

        return ExecutivePostResponse(**created_post)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating sample post: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create sample post"
        )


@router.get(
    "/executive/{executive_id}",
    response_model=List[ExecutivePostResponse],
    responses={
        403: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def list_sample_posts(
    executive_id: int
) -> List[ExecutivePostResponse]:
    """
    Get all sample posts for a specific executive.

    Args:
        executive_id: UUID of the executive

    Returns:
        List[ExecutivePostResponse]: List of sample posts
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

        # Get sample posts
        result = supabase.table("executive_posts")\
            .select("*")\
            .eq("executive_id", executive_id)\
            .order("posted_date", desc=True)\
            .execute()

        posts = result.data or []

        logger.info(
            f"Retrieved {len(posts)} sample posts for executive",
            extra={
                "executive_id": str(executive_id)
            }
        )

        return [ExecutivePostResponse(**post) for post in posts]

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error listing sample posts: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve sample posts"
        )


@router.delete(
    "/{post_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def delete_sample_post(
    post_id: int
) -> None:
    """
    Delete a sample post.

    Args:
        post_id: UUID of the sample post
    """
    try:
        supabase = get_supabase()

        # Verify sample post exists
        check_result = supabase.table("executive_posts")\
            .select("id")\
            .eq("id", post_id)\
            .execute()

        if not check_result.data or len(check_result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Sample post not found"
            )

        # Delete sample post
        result = supabase.table("executive_posts")\
            .delete()\
            .eq("id", post_id)\
            .execute()

        if not result.data or len(result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Sample post not found"
            )

        logger.info(
            f"Deleted sample post",
            extra={
                "post_id": str(post_id)
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting sample post: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete sample post"
        )
