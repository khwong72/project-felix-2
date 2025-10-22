"""
Auto Generation Scheduler - Daily job to maintain 7-day rolling post buffer.

Runs daily to ensure each active executive has 7 days worth of queued posts
for each platform (LinkedIn, Twitter).
"""
from typing import List, Dict, Any
from datetime import datetime, timedelta
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from app.core.supabase import get_supabase
from app.core.logging import logger
from app.services.topic_suggester import TopicSuggester
from app.services.orchestrator import ContentOrchestrator
import asyncio


class AutoGenerationScheduler:
    """
    Scheduler for automatic content generation to maintain rolling 7-day buffer.
    """

    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self.topic_suggester = TopicSuggester()
        self.orchestrator = ContentOrchestrator()
        self._is_running = False

    def start(self, run_time: str = "02:00"):
        """
        Start the scheduler to run daily.

        Args:
            run_time: Time to run daily in HH:MM format (default: 2 AM)
        """
        if self._is_running:
            logger.warning("[AutoGenScheduler] Scheduler already running")
            return

        # Parse run time
        hour, minute = map(int, run_time.split(":"))

        # Add daily job
        self.scheduler.add_job(
            self.run_daily_generation,
            CronTrigger(hour=hour, minute=minute),
            id="daily_post_generation",
            name="Daily Post Generation",
            replace_existing=True
        )

        # Start scheduler
        self.scheduler.start()
        self._is_running = True

        logger.info(
            f"[AutoGenScheduler] Scheduler started, will run daily at {run_time}",
            extra={"run_time": run_time}
        )

    def stop(self):
        """Stop the scheduler."""
        if self._is_running:
            self.scheduler.shutdown()
            self._is_running = False
            logger.info("[AutoGenScheduler] Scheduler stopped")

    async def run_daily_generation(self):
        """
        Main daily job: Generate posts for all active executives.

        For each active executive:
        1. Check queued posts for past 7 days (per platform)
        2. If < 7 days worth, generate more
        3. Schedule new posts with backdated dates (7 days ago to today)
        """
        logger.info("[AutoGenScheduler] Starting daily auto-generation job")
        start_time = datetime.utcnow()

        try:
            # Get all active executives across all projects
            executives = await self._get_active_executives()

            logger.info(
                f"[AutoGenScheduler] Found {len(executives)} active executives",
                extra={"count": len(executives)}
            )

            total_generated = 0
            platforms = ["linkedin", "twitter"]

            for exec_data in executives:
                executive_id = exec_data["id"]
                executive_name = exec_data.get("name", "Unknown")
                project_id = exec_data.get("project_id")

                logger.info(
                    f"[AutoGenScheduler] Processing executive: {executive_name}",
                    extra={"executive_id": executive_id, "executive_name": executive_name}
                )

                for platform in platforms:
                    try:
                        # Check if this executive has a URL for this platform
                        if not self._has_platform_url(exec_data, platform):
                            logger.info(
                                f"[AutoGenScheduler] Skipping {platform} for {executive_name} (no URL)",
                                extra={"executive_id": executive_id, "platform": platform}
                            )
                            continue

                        # Get queued posts for past 7 days
                        queued_count = await self._get_queued_posts_count(
                            executive_id,
                            platform,
                            days_ahead=7
                        )

                        needed = 7 - queued_count

                        logger.info(
                            f"[AutoGenScheduler] {platform.capitalize()}: {queued_count}/7 posts queued",
                            extra={
                                "executive_id": executive_id,
                                "platform": platform,
                                "queued": queued_count,
                                "needed": needed
                            }
                        )

                        if needed <= 0:
                            logger.info(
                                f"[AutoGenScheduler] {platform.capitalize()} buffer full for {executive_name}"
                            )
                            continue

                        # Generate needed posts
                        generated = await self._generate_posts_for_executive(
                            executive_id=executive_id,
                            executive_name=executive_name,
                            project_id=project_id,
                            platform=platform,
                            count=needed
                        )

                        total_generated += generated

                        # Small delay between executives to avoid rate limits
                        await asyncio.sleep(2)

                    except Exception as e:
                        logger.error(
                            f"[AutoGenScheduler] Error processing {platform} for {executive_name}: {str(e)}",
                            exc_info=True
                        )
                        # Continue with next platform

            # Job complete
            elapsed = (datetime.utcnow() - start_time).total_seconds()
            logger.info(
                f"[AutoGenScheduler] Daily job complete",
                extra={
                    "total_generated": total_generated,
                    "elapsed_seconds": elapsed,
                    "executives_processed": len(executives)
                }
            )

        except Exception as e:
            logger.error(
                f"[AutoGenScheduler] Daily job failed: {str(e)}",
                exc_info=True
            )

    async def _get_active_executives(self) -> List[Dict[str, Any]]:
        """
        Get all active executives across all active projects.

        Returns:
            List of executive records
        """
        try:
            supabase = get_supabase()

            # Get all active projects
            projects_result = supabase.table("projects")\
                .select("id")\
                .eq("is_active", True)\
                .execute()

            if not projects_result.data:
                return []

            project_ids = [p["id"] for p in projects_result.data]

            # Get all active executives for these projects
            executives_result = supabase.table("executives")\
                .select("id, name, project_id, linkedin_url, twitter_url")\
                .in_("project_id", project_ids)\
                .eq("is_active", True)\
                .execute()

            return executives_result.data if executives_result.data else []

        except Exception as e:
            logger.error(
                f"[AutoGenScheduler] Error fetching active executives: {str(e)}",
                exc_info=True
            )
            return []

    def _has_platform_url(self, exec_data: Dict[str, Any], platform: str) -> bool:
        """
        Check if executive has a URL for the given platform.

        Args:
            exec_data: Executive data
            platform: Platform to check

        Returns:
            True if executive has URL for platform
        """
        if platform == "linkedin":
            return bool(exec_data.get("linkedin_url"))
        elif platform == "twitter":
            return bool(exec_data.get("twitter_url"))
        return False

    async def _get_queued_posts_count(
        self,
        executive_id: int,
        platform: str,
        days_ahead: int = 7
    ) -> int:
        """
        Count queued posts for an executive in the PAST N days (backdated posts).

        Args:
            executive_id: ID of the executive
            platform: Platform to check
            days_ahead: Number of days to look back (despite name, this is backwards from today)

        Returns:
            Count of queued posts
        """
        try:
            supabase = get_supabase()

            # Calculate date range - from N days ago to now
            now = datetime.utcnow()
            past_date = now - timedelta(days=days_ahead)

            # Query for scheduled posts in this window (past dates)
            result = supabase.table("generated_posts")\
                .select("id", count="exact")\
                .eq("executive_id", executive_id)\
                .eq("platform", platform)\
                .gte("scheduled_for", past_date.isoformat())\
                .lte("scheduled_for", now.isoformat())\
                .execute()

            return result.count if result.count is not None else 0

        except Exception as e:
            logger.error(
                f"[AutoGenScheduler] Error counting queued posts: {str(e)}",
                exc_info=True
            )
            return 0

    async def _generate_posts_for_executive(
        self,
        executive_id: int,
        executive_name: str,
        project_id: int,
        platform: str,
        count: int
    ) -> int:
        """
        Generate posts for an executive.

        Args:
            executive_id: ID of the executive
            executive_name: Name of the executive
            project_id: ID of the project
            platform: Platform to generate for
            count: Number of posts to generate

        Returns:
            Number of posts successfully generated
        """
        logger.info(
            f"[AutoGenScheduler] Generating {count} {platform} posts for {executive_name}",
            extra={
                "executive_id": executive_id,
                "platform": platform,
                "count": count
            }
        )

        generated_count = 0

        try:
            # Calculate schedule dates (evenly distributed over past 7 days)
            schedule_dates = self._calculate_schedule_dates(count, days_span=7)

            # Generate posts for each date (one topic per date with date-specific news)
            for i in range(count):
                try:
                    scheduled_time = schedule_dates[i]

                    logger.info(
                        f"[AutoGenScheduler] Generating post {i+1}/{count} for date {scheduled_time.strftime('%Y-%m-%d')}",
                        extra={
                            "executive_id": executive_id,
                            "platform": platform,
                            "scheduled_date": scheduled_time.isoformat()
                        }
                    )

                    # Get topic suggestion for THIS SPECIFIC DATE
                    topics = await self.topic_suggester.suggest_topics(
                        project_id=project_id,
                        platform=platform,
                        count=1,  # Only need 1 topic per date
                        avoid_recent_days=30,
                        prioritize_news=True,
                        specific_date=scheduled_time  # Query news from this specific date
                    )

                    if not topics:
                        logger.warning(
                            f"[AutoGenScheduler] No topic generated for date {scheduled_time.strftime('%Y-%m-%d')}",
                            extra={"executive_id": executive_id, "date": scheduled_time.isoformat()}
                        )
                        continue

                    topic = topics[0]

                    logger.info(
                        f"[AutoGenScheduler] Topic for {scheduled_time.strftime('%Y-%m-%d')}: {topic}",
                        extra={
                            "executive_id": executive_id,
                            "topic": topic,
                            "platform": platform
                        }
                    )

                    # Generate content using orchestrator
                    result = await self.orchestrator.generate_content(
                        executive_id=executive_id,
                        topic=topic,
                        platform=platform,
                        style_preset="thought_leadership"
                    )

                    # Save post to database
                    await self._save_generated_post(
                        executive_id=executive_id,
                        platform=platform,
                        topic=topic,
                        result=result,
                        scheduled_for=scheduled_time
                    )

                    generated_count += 1

                    logger.info(
                        f"[AutoGenScheduler] Successfully generated post {i+1}/{count} for {scheduled_time.strftime('%Y-%m-%d')}",
                        extra={"executive_id": executive_id, "topic": topic}
                    )

                    # Small delay between generations
                    await asyncio.sleep(1)

                except Exception as e:
                    logger.error(
                        f"[AutoGenScheduler] Failed to generate post for date '{schedule_dates[i].strftime('%Y-%m-%d')}': {str(e)}",
                        exc_info=True
                    )
                    # Continue with next date

            logger.info(
                f"[AutoGenScheduler] Generated {generated_count}/{count} posts for {executive_name}",
                extra={
                    "executive_id": executive_id,
                    "platform": platform,
                    "generated": generated_count
                }
            )

            return generated_count

        except Exception as e:
            logger.error(
                f"[AutoGenScheduler] Error in post generation: {str(e)}",
                exc_info=True
            )
            return generated_count

    def _calculate_schedule_dates(self, count: int, days_span: int = 7) -> List[datetime]:
        """
        Calculate evenly distributed schedule dates over the PAST N days (backdated).

        Args:
            count: Number of posts to schedule
            days_span: Number of days to distribute over (going backwards from today)

        Returns:
            List of datetime objects for scheduling (past dates up to today)
        """
        now = datetime.utcnow()
        dates = []

        # Start from N days ago
        start_date = now - timedelta(days=days_span - 1)

        # Distribute evenly across the days (1 post per day if count == days_span)
        interval_hours = (days_span * 24) / count

        for i in range(count):
            # Schedule at intervals starting from past date
            scheduled_time = start_date + timedelta(hours=interval_hours * i)
            dates.append(scheduled_time)

        return dates

    async def _save_generated_post(
        self,
        executive_id: int,
        platform: str,
        topic: str,
        result: Dict[str, Any],
        scheduled_for: datetime
    ) -> bool:
        """
        Save generated post to database.

        Args:
            executive_id: ID of the executive
            platform: Platform for the post
            topic: Topic of the post
            result: Generation result from orchestrator
            scheduled_for: When to schedule the post

        Returns:
            True if successful
        """
        try:
            supabase = get_supabase()

            # Build post data with ONLY the minimum required fields that exist in database
            post_data = {
                "executive_id": executive_id,
                "topic": topic,
                "content": result["content"],
                "platform": platform,
                "status": "DRAFT",  # Valid enum values: ARCHIVED, DRAFT, PUBLISHED, QUEUED (UPPERCASE)
                "content_mode": "AUTOMATIC_NEWS",  # Valid enum values: CREATE_FOR_YOU, AUTOMATIC_NEWS, QUEUE
                "scheduled_for": scheduled_for.isoformat(),
            }

            insert_result = supabase.table("generated_posts").insert(post_data).execute()

            if insert_result.data and len(insert_result.data) > 0:
                post_id = insert_result.data[0]["id"]
                logger.info(
                    f"[AutoGenScheduler] Saved post to database",
                    extra={
                        "post_id": post_id,
                        "executive_id": executive_id,
                        "platform": platform,
                        "scheduled_for": scheduled_for.isoformat()
                    }
                )
                return True
            else:
                logger.error("[AutoGenScheduler] Failed to save post - no data returned")
                return False

        except Exception as e:
            logger.error(
                f"[AutoGenScheduler] Error saving post: {str(e)}",
                exc_info=True
            )
            return False


# Global scheduler instance
_scheduler_instance = None


def get_scheduler() -> AutoGenerationScheduler:
    """Get or create the global scheduler instance."""
    global _scheduler_instance
    if _scheduler_instance is None:
        _scheduler_instance = AutoGenerationScheduler()
    return _scheduler_instance
