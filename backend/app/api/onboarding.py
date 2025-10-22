"""
Onboarding API endpoints - Automated company onboarding with Apollo.io.
"""
from typing import List, Dict, Any
from fastapi import APIRouter, HTTPException, status, BackgroundTasks
from pydantic import BaseModel, Field
from app.core.supabase import get_supabase
from app.core.logging import logger
from app.services.apollo_service import ApolloService
from app.services.perplexity_service import PerplexityService
from app.services.scraping_jobs import scrape_executive_posts_background
from app.models.schemas import ProjectResponse, ExecutiveResponse, ErrorResponse
import json

router = APIRouter(prefix="/onboard", tags=["onboarding"])


# Request/Response Models
class OnboardRequest(BaseModel):
    """Request model for onboarding a company."""
    company_url: str = Field(..., min_length=1, description="Company website URL or domain")


class OnboardResponse(BaseModel):
    """Response model for successful onboarding."""
    project: ProjectResponse
    executives: List[ExecutiveResponse]
    message: str


@router.post(
    "",
    response_model=OnboardResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    }
)
async def onboard_company(
    request: OnboardRequest,
    background_tasks: BackgroundTasks
) -> OnboardResponse:
    """
    Automatically onboard a company using Apollo.io.

    This endpoint:
    1. Extracts domain from the provided URL
    2. Enriches company data using Apollo.io
    3. Creates a project in the database
    4. Finds executives at the company
    5. Creates executive records
    6. Returns the complete onboarded data

    Args:
        request: OnboardRequest with company_url

    Returns:
        OnboardResponse: Created project with executives and success message

    Raises:
        400: Invalid URL or company not found
        500: Internal server error
    """
    apollo = ApolloService()
    supabase = get_supabase()

    try:
        # Step 1: Enrich company data
        logger.info(f"[Onboarding] Starting onboarding for: {request.company_url}")

        try:
            company_data = apollo.enrich_company(request.company_url)
        except Exception as e:
            logger.error(f"[Onboarding] Failed to enrich company: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Could not find company information. Please check the URL and try again. Error: {str(e)}"
            )

        # Step 2: Create project with enriched data
        project_description = _generate_project_description(company_data)

        project_payload = {
            "name": company_data["name"],
            "description": project_description
        }

        logger.info(f"[Onboarding] Creating project for: {company_data['name']}")

        try:
            project_result = supabase.table("projects").insert(project_payload).execute()

            if not project_result.data or len(project_result.data) == 0:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to create project in database"
                )

            created_project = project_result.data[0]
            project_id = created_project["id"]

            logger.info(
                f"[Onboarding] Project created successfully",
                extra={
                    "project_id": project_id,
                    "company_name": company_data['name']
                }
            )

        except Exception as e:
            logger.error(f"[Onboarding] Database error creating project: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create project"
            )

        # Step 2.5: Extract and save company tags
        logger.info(f"[Onboarding] Extracting company tags for: {company_data['name']}")

        try:
            # First, use tags from Apollo (already extracted in enrich_company)
            apollo_tags = company_data.get("tags", [])
            logger.info(
                f"[Onboarding] Apollo provided {len(apollo_tags)} tags: {apollo_tags}",
                extra={"apollo_tags": apollo_tags}
            )

            # ALWAYS try to enhance with Perplexity (not just when < 5)
            perplexity_tags = []
            logger.info(f"[Onboarding] Enhancing with Perplexity (Apollo provided {len(apollo_tags)} tags)")
            try:
                perplexity_tags = _extract_company_tags_perplexity(company_data, project_description)
                logger.info(
                    f"[Onboarding] Perplexity provided {len(perplexity_tags)} tags: {perplexity_tags}",
                    extra={"perplexity_tags": perplexity_tags}
                )
            except Exception as perp_error:
                logger.error(
                    f"[Onboarding] Perplexity tag extraction failed: {str(perp_error)}",
                    exc_info=True
                )
                # Continue with Apollo tags only

            # Combine and deduplicate ALL tags from both sources
            all_tags = list(dict.fromkeys(apollo_tags + perplexity_tags))
            tags = all_tags[:10]

            logger.info(
                f"[Onboarding] Combined tags: Apollo ({len(apollo_tags)}) + Perplexity ({len(perplexity_tags)}) = {len(tags)} final",
                extra={"combined_tags": tags}
            )

            # GUARANTEED MINIMUM: If still no tags, use fallback
            if len(tags) == 0:
                logger.warning(
                    "[Onboarding] No tags extracted from Apollo or Perplexity, using fallback"
                )
                tags = _fallback_tags(company_data)
                logger.info(f"[Onboarding] Fallback provided {len(tags)} tags: {tags}")

            # Update project with tags
            supabase.table("projects").update({
                "tags": json.dumps(tags)
            }).eq("id", project_id).execute()

            logger.info(
                f"[Onboarding] Successfully saved {len(tags)} tags to project",
                extra={
                    "project_id": project_id,
                    "tags": tags,
                    "source": "apollo+perplexity" if perplexity_tags else ("apollo" if apollo_tags else "fallback")
                }
            )
        except Exception as e:
            # Even if tag extraction fails, provide fallback tags
            logger.error(f"[Onboarding] Error in tag extraction process: {str(e)}", exc_info=True)
            try:
                fallback_tags = _fallback_tags(company_data)
                supabase.table("projects").update({
                    "tags": json.dumps(fallback_tags)
                }).eq("id", project_id).execute()
                logger.warning(f"[Onboarding] Used fallback tags due to error: {fallback_tags}")
            except Exception as fallback_error:
                logger.error(f"[Onboarding] Even fallback tags failed: {str(fallback_error)}")

        # Step 3: Find executives
        logger.info(f"[Onboarding] Finding executives for: {company_data['name']}")

        try:
            executives_data = apollo.find_executives(request.company_url, limit=10)
        except Exception as e:
            # Log warning but continue - project is already created
            logger.warning(f"[Onboarding] Failed to find executives: {str(e)}")
            executives_data = []

        # Step 4: Create executive records
        created_executives = []

        if executives_data:
            logger.info(f"[Onboarding] Creating {len(executives_data)} executive records")

            for exec_data in executives_data:
                try:
                    executive_payload = {
                        "project_id": project_id,
                        "name": exec_data["name"],
                        "title": exec_data["title"],
                        "linkedin_url": exec_data.get("linkedin_url"),
                        "bio": None  # Will be populated later or manually
                    }

                    exec_result = supabase.table("executives").insert(executive_payload).execute()

                    if exec_result.data and len(exec_result.data) > 0:
                        created_executive = exec_result.data[0]
                        created_executives.append(created_executive)

                        # Step 4.5: Trigger LinkedIn scraping if executive has LinkedIn URL
                        if exec_data.get("linkedin_url"):
                            try:
                                executive_id = created_executive["id"]
                                background_tasks.add_task(scrape_executive_posts_background, executive_id)
                                logger.info(
                                    f"[Onboarding] Triggered scraping for: {exec_data['name']}",
                                    extra={"executive_id": executive_id}
                                )
                            except Exception as scrape_error:
                                # Log but don't fail onboarding if scraping fails to start
                                logger.warning(
                                    f"[Onboarding] Failed to trigger scraping for {exec_data['name']}: {str(scrape_error)}"
                                )

                except Exception as e:
                    # Log but continue with other executives
                    logger.warning(
                        f"[Onboarding] Failed to create executive {exec_data['name']}: {str(e)}"
                    )
                    continue

        # Step 5: Prepare response
        executive_count = len(created_executives)
        message = _generate_success_message(company_data["name"], executive_count)

        logger.info(
            f"[Onboarding] Onboarding completed successfully",
            extra={
                "project_id": project_id,
                "company_name": company_data['name'],
                "executives_count": executive_count
            }
        )

        return OnboardResponse(
            project=ProjectResponse(**created_project),
            executives=[ExecutiveResponse(**exec) for exec in created_executives],
            message=message
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[Onboarding] Unexpected error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred during onboarding"
        )


def _generate_project_description(company_data: Dict[str, Any]) -> str:
    """Generate a project description based on company data."""
    industry = company_data.get("industry", "Technology")
    size = company_data.get("size", "Unknown size")
    description = company_data.get("description", "")

    return f"{description}\n\nIndustry: {industry}\nCompany Size: {size}"


def _generate_success_message(company_name: str, executive_count: int) -> str:
    """Generate a success message for the onboarding."""
    if executive_count == 0:
        return f"Successfully imported {company_name}. No executives found - you can add them manually."
    elif executive_count == 1:
        return f"Successfully imported {company_name} with 1 executive!"
    else:
        return f"Successfully imported {company_name} with {executive_count} executives!"


def _extract_company_tags_perplexity(company_data: Dict[str, Any], description: str) -> List[str]:
    """
    Extract company tags/topics using Perplexity (fallback/enhancement method).

    Args:
        company_data: Company information from Apollo
        description: Generated project description

    Returns:
        List of tags (5-10 key topics/themes)
    """
    perplexity = PerplexityService()

    company_name = company_data.get("name", "")
    industry = company_data.get("industry", "")
    company_desc = company_data.get("description", "")

    query = f"""Analyze {company_name} (Industry: {industry}) and identify 5-10 key topics, technologies, themes, or industry trends they focus on.

Company description: {company_desc}

Return ONLY a JSON array of tags (strings), nothing else. Example: ["blockchain", "DeFi", "stablecoins", "payments"]

Tags should be:
- Specific and relevant to the company's focus
- Industry-specific topics, technologies, or trends
- Suitable for content generation topics
- Single words or short phrases (2-3 words max)"""

    try:
        result = perplexity.search(query, temperature=0.3)
        content = result["content"].strip()

        # Try to parse the JSON response
        # Handle cases where the model might wrap the JSON in markdown code blocks
        if content.startswith("```"):
            # Extract JSON from markdown code block
            lines = content.split("\n")
            json_lines = []
            in_code_block = False
            for line in lines:
                if line.startswith("```"):
                    in_code_block = not in_code_block
                    continue
                if in_code_block or (not line.startswith("```")):
                    json_lines.append(line)
            content = "\n".join(json_lines).strip()

        tags = json.loads(content)

        # Validate that it's a list of strings
        if isinstance(tags, list) and all(isinstance(tag, str) for tag in tags):
            # Limit to 10 tags
            return tags[:10]
        else:
            logger.warning(f"[Onboarding] Invalid tags format: {tags}")
            return _fallback_tags(company_data)

    except json.JSONDecodeError as e:
        logger.warning(f"[Onboarding] Failed to parse tags JSON: {str(e)}")
        return _fallback_tags(company_data)
    except Exception as e:
        logger.warning(f"[Onboarding] Error extracting tags: {str(e)}")
        return _fallback_tags(company_data)


def _fallback_tags(company_data: Dict[str, Any]) -> List[str]:
    """
    Generate fallback tags based on company industry.

    GUARANTEED to return at least 5 meaningful tags.

    Args:
        company_data: Company information from Apollo

    Returns:
        List of at least 5 generic but relevant tags
    """
    industry = company_data.get("industry", "Technology")
    company_name = company_data.get("name", "")

    # Start with industry
    tags = [industry]

    # Industry-specific tags
    industry_lower = industry.lower()
    if "tech" in industry_lower or "software" in industry_lower:
        tags.extend(["software", "innovation", "digital transformation"])
    elif "finance" in industry_lower or "fintech" in industry_lower:
        tags.extend(["fintech", "payments", "financial services"])
    elif "health" in industry_lower or "medical" in industry_lower:
        tags.extend(["healthcare", "medical technology", "patient care"])
    elif "retail" in industry_lower or "commerce" in industry_lower:
        tags.extend(["e-commerce", "retail", "consumer"])
    elif "marketing" in industry_lower or "advertising" in industry_lower:
        tags.extend(["marketing", "advertising", "branding"])
    else:
        # Generic business tags
        tags.extend(["business", "innovation", "industry trends"])

    # Always add some universal business topics
    universal_tags = ["leadership", "growth", "strategy", "technology", "innovation", "trends"]
    tags.extend(universal_tags)

    # Clean and deduplicate
    tags = list(dict.fromkeys([tag.strip() for tag in tags if tag]))

    # Ensure we have at least 5 tags
    if len(tags) < 5:
        additional = ["business development", "market insights", "thought leadership"]
        tags.extend(additional)
        tags = list(dict.fromkeys(tags))

    # Return 5-8 tags
    return tags[:8]
