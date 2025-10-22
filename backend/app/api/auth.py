"""
API authentication middleware and dependencies.
"""
from typing import Optional
from uuid import UUID
from fastapi import Header, HTTPException, status
from app.core.supabase import get_supabase
from app.core.logging import logger


async def get_current_user(
    x_api_key: Optional[str] = Header(None, alias="X-API-Key")
) -> dict:
    """
    Dependency to validate API key and return current user.

    Args:
        x_api_key: API key from request header

    Returns:
        dict: User data from database

    Raises:
        HTTPException: If API key is missing or invalid
    """
    if not x_api_key:
        logger.warning("API request without API key")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key required",
            headers={"WWW-Authenticate": "ApiKey"},
        )

    try:
        # Query Supabase for user with this API key
        supabase = get_supabase()
        result = supabase.table("users").select("*").eq("api_key", x_api_key).execute()

        if not result.data or len(result.data) == 0:
            logger.warning(f"Invalid API key attempt: {x_api_key[:10]}...")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid API key",
                headers={"WWW-Authenticate": "ApiKey"},
            )

        user = result.data[0]
        logger.info(f"Authenticated user: {user['email']}", extra={"user_id": user["id"]})
        return user

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error validating API key: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Authentication error"
        )


async def get_user_id(current_user: Optional[dict] = None) -> UUID:
    """
    Dependency to extract user ID from authenticated user.

    Args:
        current_user: User data from get_current_user dependency

    Returns:
        UUID: User ID
    """
    if not current_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not authenticated"
        )
    return UUID(current_user["id"])
