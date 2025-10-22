"""
Background job system for social media post scraping (LinkedIn, Twitter/X).
Handles async scraping without blocking API responses.
"""
import asyncio
from typing import Optional
from datetime import datetime
from app.core.supabase import get_supabase
from app.core.logging import logger
from app.services.apify_service import ApifyService


async def scrape_executive_posts_background(executive_id: str) -> None:
    """
    Background job to scrape social media posts for an executive (LinkedIn + Twitter).

    This runs asynchronously without blocking the API response.
    Updates the executive's scraping status and stores posts in the database.

    Args:
        executive_id: UUID of the executive to scrape
    """
    supabase = get_supabase()
    apify = ApifyService()

    try:
        # Step 1: Update status to in_progress
        logger.info(f"[ScrapingJob] Starting multi-platform scrape for executive: {executive_id}")

        update_result = supabase.table("executives").update({
            "scraping_status": "in_progress",
            "scraping_error": None
        }).eq("id", executive_id).execute()

        logger.info(f"[ScrapingJob] Updated executive status to in_progress: {update_result.data}")

        # Step 2: Get executive's social media URLs
        result = supabase.table("executives").select("*").eq("id", executive_id).execute()

        if not result.data or len(result.data) == 0:
            raise Exception(f"Executive not found: {executive_id}")

        executive = result.data[0]
        linkedin_url = executive.get("linkedin_url")
        twitter_url = executive.get("twitter_url")

        if not linkedin_url and not twitter_url:
            raise Exception("No LinkedIn or Twitter URL found for executive")

        all_posts = []

        # Step 3a: Scrape LinkedIn posts (if URL exists)
        if linkedin_url:
            logger.info(
                f"[ScrapingJob] Scraping LinkedIn for {executive.get('name', 'Unknown')}: {linkedin_url}",
                extra={"executive_id": executive_id, "linkedin_url": linkedin_url}
            )
            try:
                linkedin_posts = await apify.scrape_linkedin_posts(linkedin_url, limit=20)
                logger.info(
                    f"[ScrapingJob] Apify returned {len(linkedin_posts) if linkedin_posts else 0} LinkedIn posts",
                    extra={"executive_id": executive_id, "posts_count": len(linkedin_posts) if linkedin_posts else 0}
                )

                if linkedin_posts:
                    all_posts.extend(linkedin_posts)

                    # Log first post content to verify uniqueness
                    logger.info(
                        f"[ScrapingJob] First LinkedIn post preview: {linkedin_posts[0].get('content', '')[:100]}...",
                        extra={"executive_id": executive_id}
                    )
            except Exception as scrape_error:
                logger.error(f"[ScrapingJob] LinkedIn scraping error: {str(scrape_error)}", exc_info=True)
                # Continue to Twitter even if LinkedIn fails

        # Step 3b: Scrape Twitter posts (if URL exists)
        if twitter_url:
            logger.info(
                f"[ScrapingJob] Scraping Twitter for {executive.get('name', 'Unknown')}: {twitter_url}",
                extra={"executive_id": executive_id, "twitter_url": twitter_url}
            )
            try:
                twitter_posts = await apify.scrape_twitter_posts(twitter_url, limit=20)
                logger.info(
                    f"[ScrapingJob] Apify returned {len(twitter_posts) if twitter_posts else 0} Twitter posts",
                    extra={"executive_id": executive_id, "posts_count": len(twitter_posts) if twitter_posts else 0}
                )

                if twitter_posts:
                    all_posts.extend(twitter_posts)

                    # Log first post content
                    logger.info(
                        f"[ScrapingJob] First Twitter post preview: {twitter_posts[0].get('content', '')[:100]}...",
                        extra={"executive_id": executive_id}
                    )
            except Exception as scrape_error:
                logger.error(f"[ScrapingJob] Twitter scraping error: {str(scrape_error)}", exc_info=True)
                # Continue even if Twitter fails

        if not all_posts:
            # No posts found - mark as completed with 0 count
            logger.warning(f"[ScrapingJob] No posts found across all platforms for executive {executive_id}")
            supabase.table("executives").update({
                "scraping_status": "completed",
                "posts_scraped_count": 0,
                "last_scraped_at": datetime.utcnow().isoformat()
            }).eq("id", executive_id).execute()
            return

        posts = all_posts

        # Step 4: Store posts in database
        posts_created = 0
        posts_skipped = 0
        for i, post in enumerate(posts):
            try:
                post_content = post["content"]

                # Check if this exact content already exists for this executive (prevent duplicates)
                existing = supabase.table("executive_posts").select("id").eq(
                    "executive_id", executive_id
                ).eq("content", post_content).execute()

                if existing.data and len(existing.data) > 0:
                    logger.warning(f"[ScrapingJob] Skipping duplicate post {i+1}/{len(posts)} for executive {executive_id}")
                    posts_skipped += 1
                    continue

                post_payload = {
                    "executive_id": executive_id,
                    "content": post_content,
                    "platform": post.get("platform", "linkedin"),
                    "posted_date": post.get("posted_date").isoformat() if post.get("posted_date") else None,
                    "engagement_metrics": post.get("engagement_metrics", {})
                }

                logger.info(f"[ScrapingJob] Inserting post {i+1}/{len(posts)}: {post_payload['content'][:50]}...")
                insert_result = supabase.table("executive_posts").insert(post_payload).execute()
                logger.info(f"[ScrapingJob] Successfully inserted post {i+1}, ID: {insert_result.data[0]['id'] if insert_result.data else 'unknown'}")
                posts_created += 1

            except Exception as e:
                # Log but continue with other posts
                logger.error(f"[ScrapingJob] Failed to store post {i+1}: {str(e)}", exc_info=True)
                continue

        if posts_skipped > 0:
            logger.warning(
                f"[ScrapingJob] Skipped {posts_skipped} duplicate posts for executive {executive_id}",
                extra={"executive_id": executive_id, "skipped_count": posts_skipped}
            )

        # Step 5: Update executive with completion status
        supabase.table("executives").update({
            "scraping_status": "completed",
            "posts_scraped_count": posts_created,
            "last_scraped_at": datetime.utcnow().isoformat(),
            "scraping_error": None
        }).eq("id", executive_id).execute()

        logger.info(
            f"[ScrapingJob] Successfully scraped {posts_created} posts",
            extra={
                "executive_id": executive_id,
                "posts_count": posts_created
            }
        )

    except Exception as e:
        # Update status to failed with error message
        error_message = str(e)
        logger.error(
            f"[ScrapingJob] Failed to scrape executive {executive_id}: {error_message}",
            exc_info=True
        )

        try:
            supabase.table("executives").update({
                "scraping_status": "failed",
                "scraping_error": error_message[:500]  # Limit error message length
            }).eq("id", executive_id).execute()
        except Exception as update_error:
            logger.error(f"[ScrapingJob] Failed to update error status: {str(update_error)}")


async def scrape_all_executives_for_project(project_id: str) -> None:
    """
    Trigger scraping for all executives in a project.

    Called after Apollo onboarding to automatically scrape all imported executives.
    Runs in background without blocking the API response.

    Args:
        project_id: UUID of the project
    """
    supabase = get_supabase()

    try:
        logger.info(f"[ScrapingJob] Starting bulk scrape for project: {project_id}")

        # Get all executives for the project with LinkedIn URLs
        result = supabase.table("executives").select("*").eq(
            "project_id", project_id
        ).execute()

        if not result.data:
            logger.info(f"[ScrapingJob] No executives found for project: {project_id}")
            return

        executives = result.data

        # Filter executives with social media URLs (LinkedIn or Twitter)
        executives_to_scrape = [
            exec for exec in executives
            if exec.get("linkedin_url") or exec.get("twitter_url")
        ]

        if not executives_to_scrape:
            logger.info(f"[ScrapingJob] No executives with social media URLs in project: {project_id}")
            return

        logger.info(
            f"[ScrapingJob] Found {len(executives_to_scrape)} executives to scrape"
        )

        # Scrape executives SEQUENTIALLY to avoid race conditions and caching issues
        # This ensures each executive gets their own unique posts
        for i, executive in enumerate(executives_to_scrape):
            executive_id = executive["id"]
            executive_name = executive.get("name", "Unknown")
            linkedin_url = executive.get("linkedin_url", "N/A")
            twitter_url = executive.get("twitter_url", "N/A")

            logger.info(
                f"[ScrapingJob] Scraping executive {i+1}/{len(executives_to_scrape)}: {executive_name}",
                extra={
                    "executive_id": executive_id,
                    "executive_name": executive_name,
                    "linkedin_url": linkedin_url,
                    "twitter_url": twitter_url
                }
            )

            # Set initial status to pending
            supabase.table("executives").update({
                "scraping_status": "pending"
            }).eq("id", executive_id).execute()

            # Scrape this executive (AWAIT to ensure sequential execution)
            try:
                await scrape_executive_posts_background(executive_id)
                logger.info(f"[ScrapingJob] Completed scraping for: {executive_name}")
            except Exception as scrape_error:
                logger.error(
                    f"[ScrapingJob] Failed to scrape {executive_name}: {str(scrape_error)}",
                    exc_info=True
                )
                # Continue with next executive even if this one fails

            # Add delay between scrapes to avoid rate limits
            if i < len(executives_to_scrape) - 1:
                logger.info(f"[ScrapingJob] Waiting 5 seconds before next scrape...")
                await asyncio.sleep(5)  # 5 second delay between scrapes

        logger.info(
            f"[ScrapingJob] Completed scraping for {len(executives_to_scrape)} executives",
            extra={"project_id": project_id, "executive_count": len(executives_to_scrape)}
        )

    except Exception as e:
        logger.error(
            f"[ScrapingJob] Error in bulk scrape for project {project_id}: {str(e)}",
            exc_info=True
        )


# These functions are now directly used with FastAPI BackgroundTasks
# No synchronous wrappers needed - call the async functions directly from async endpoints
