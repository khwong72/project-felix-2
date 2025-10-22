"""
Projects API endpoints - NO AUTHENTICATION REQUIRED.
"""
from typing import List
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from app.core.supabase import get_supabase
from app.core.logging import logger
from app.models.schemas import (
    ProjectCreate,
    ProjectUpdate,
    ProjectResponse,
    ErrorResponse
)
import json


class TagsUpdate(BaseModel):
    """Schema for updating project tags."""
    tags: List[str]

router = APIRouter(prefix="/projects", tags=["projects"])


@router.post(
    "",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        500: {"model": ErrorResponse}
    }
)
async def create_project(
    project: ProjectCreate
) -> ProjectResponse:
    """
    Create a new project (no authentication required).

    Args:
        project: Project creation data

    Returns:
        ProjectResponse: Created project data
    """
    try:
        supabase = get_supabase()

        # Create project - user_id will be NULL (no auth)
        project_data = {
            "name": project.name,
            "description": project.description
        }

        result = supabase.table("projects").insert(project_data).execute()

        if not result.data or len(result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create project"
            )

        created_project = result.data[0]
        logger.info(
            f"Created project: {created_project['name']}",
            extra={
                "project_id": created_project["id"]
            }
        )

        return ProjectResponse(**created_project)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating project: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create project"
        )


@router.get(
    "",
    response_model=List[ProjectResponse],
    responses={
        500: {"model": ErrorResponse}
    }
)
async def list_projects() -> List[ProjectResponse]:
    """
    Get all projects (no authentication required).

    Returns:
        List[ProjectResponse]: List of all projects
    """
    try:
        supabase = get_supabase()

        # Get ALL projects (no user filtering)
        result = supabase.table("projects")\
            .select("*")\
            .order("created_at", desc=True)\
            .execute()

        projects = result.data or []

        logger.info(f"Retrieved {len(projects)} projects")

        return [ProjectResponse(**project) for project in projects]

    except Exception as e:
        logger.error(f"Error listing projects: {str(e)}", exc_info=True)
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve projects: {str(e)}"
        )


@router.get(
    "/{project_id}",
    response_model=ProjectResponse,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def get_project(
    project_id: int
) -> ProjectResponse:
    """
    Get a specific project by ID.

    Args:
        project_id: UUID of the project

    Returns:
        ProjectResponse: Project data
    """
    try:
        supabase = get_supabase()

        # Get project
        result = supabase.table("projects")\
            .select("*")\
            .eq("id", project_id)\
            .execute()

        if not result.data or len(result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )

        project = result.data[0]
        return ProjectResponse(**project)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting project: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve project"
        )


@router.patch(
    "/{project_id}",
    response_model=ProjectResponse,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def update_project(
    project_id: int,
    project_update: ProjectUpdate
) -> ProjectResponse:
    """
    Update a project.

    Args:
        project_id: UUID of the project
        project_update: Fields to update

    Returns:
        ProjectResponse: Updated project data
    """
    try:
        supabase = get_supabase()

        # Build update dict with only provided fields
        update_data = {}
        if project_update.name is not None:
            update_data["name"] = project_update.name
        if project_update.description is not None:
            update_data["description"] = project_update.description
        if project_update.tags is not None:
            # Convert tags list to JSON string for storage
            import json
            update_data["tags"] = json.dumps(project_update.tags)

        if not update_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No fields to update"
            )

        # Update project
        result = supabase.table("projects")\
            .update(update_data)\
            .eq("id", project_id)\
            .execute()

        if not result.data or len(result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )

        updated_project = result.data[0]
        logger.info(
            f"Updated project: {updated_project['name']}",
            extra={
                "project_id": str(project_id)
            }
        )

        return ProjectResponse(**updated_project)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating project: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update project"
        )


@router.delete(
    "/{project_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def delete_project(
    project_id: int
) -> None:
    """
    Delete a project and all associated data (executives, posts).

    Since CASCADE DELETE is not configured in the database, we manually
    delete child records in the correct order.

    Args:
        project_id: ID of the project to delete
    """
    try:
        supabase = get_supabase()

        logger.info(f"[Projects] Attempting to delete project {project_id}")

        # Step 1: Get all executives for this project
        executives_result = supabase.table("executives")\
            .select("id")\
            .eq("project_id", project_id)\
            .execute()

        if executives_result.data:
            executive_ids = [exec["id"] for exec in executives_result.data]
            logger.info(f"[Projects] Found {len(executive_ids)} executives to delete")

            # Step 2: Delete all generated_posts for these executives
            for exec_id in executive_ids:
                posts_delete = supabase.table("generated_posts")\
                    .delete()\
                    .eq("executive_id", exec_id)\
                    .execute()
                logger.info(f"[Projects] Deleted generated_posts for executive {exec_id}")

            # Step 3: Delete all executive_posts (sample posts) for these executives
            for exec_id in executive_ids:
                sample_posts_delete = supabase.table("executive_posts")\
                    .delete()\
                    .eq("executive_id", exec_id)\
                    .execute()
                logger.info(f"[Projects] Deleted executive_posts for executive {exec_id}")

            # Step 4: Delete all executives
            executives_delete = supabase.table("executives")\
                .delete()\
                .eq("project_id", project_id)\
                .execute()
            logger.info(f"[Projects] Deleted {len(executive_ids)} executives")

        # Step 5: Finally, delete the project itself
        result = supabase.table("projects")\
            .delete()\
            .eq("id", project_id)\
            .execute()

        if not result.data or len(result.data) == 0:
            logger.warning(f"[Projects] Project {project_id} not found")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )

        logger.info(
            f"[Projects] Successfully deleted project {project_id} and all associated data",
            extra={"project_id": str(project_id)}
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            f"[Projects] Error deleting project {project_id}: {str(e)}",
            exc_info=True
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete project: {str(e)}"
        )


@router.put(
    "/{project_id}/tags",
    response_model=ProjectResponse,
    responses={
        404: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def update_project_tags(
    project_id: int,
    tags_update: TagsUpdate
) -> ProjectResponse:
    """
    Update project tags (replaces existing tags).

    Args:
        project_id: ID of the project
        tags_update: New tags list

    Returns:
        ProjectResponse: Updated project data
    """
    try:
        supabase = get_supabase()

        # Validate tags
        if not tags_update.tags:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Tags list cannot be empty"
            )

        # Update project tags
        update_data = {
            "tags": json.dumps(tags_update.tags)
        }

        result = supabase.table("projects")\
            .update(update_data)\
            .eq("id", project_id)\
            .execute()

        if not result.data or len(result.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Project not found"
            )

        updated_project = result.data[0]
        logger.info(
            f"Updated tags for project: {updated_project['name']}",
            extra={
                "project_id": project_id,
                "tags_count": len(tags_update.tags)
            }
        )

        return ProjectResponse(**updated_project)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating project tags: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update project tags"
        )
