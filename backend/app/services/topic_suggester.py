"""
Topic Suggester Service - Intelligent topic selection for content generation.

Uses company tags and Perplexity to suggest trending, relevant topics.
Prioritizes recent news, falls back to thought leadership topics.
Prevents duplicate topics within a time window.
"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from app.core.supabase import get_supabase
from app.services.perplexity_service import PerplexityService
from app.services.news_check_service import NewsCheckService
from app.core.logging import logger
import random


class TopicSuggester:
    """
    Service for suggesting content topics based on company tags, news, and trends.
    Prioritizes news-based topics, falls back to generic thought leadership.
    """

    def __init__(self):
        self.perplexity = PerplexityService()
        self.news_checker = NewsCheckService()

    async def suggest_topics(
        self,
        project_id: int,
        platform: str = "linkedin",
        count: int = 5,
        avoid_recent_days: int = 30,
        prioritize_news: bool = True,
        specific_date: Optional[datetime] = None
    ) -> List[str]:
        """
        Suggest topics for content generation.

        NEW BEHAVIOR: Prioritizes news-based topics, falls back to generic topics.

        Args:
            project_id: ID of the project
            platform: Platform for which to suggest topics
            count: Number of topics to suggest
            avoid_recent_days: Avoid topics used in last N days
            prioritize_news: If True, check news first and prioritize news topics
            specific_date: If provided, query news from this specific date only

        Returns:
            List of suggested topic strings
        """
        logger.info(
            f"[TopicSuggester] Suggesting {count} topics for project {project_id} (news priority: {prioritize_news})",
            extra={"project_id": project_id, "platform": platform}
        )

        # Get company tags
        tags = await self._get_company_tags(project_id)

        if not tags:
            logger.warning(f"[TopicSuggester] No tags found for project {project_id}")
            return await self._get_fallback_topics(platform, count)

        # Get recently used topics to avoid duplicates
        recent_topics = await self._get_recent_topics(
            project_id,
            days_back=avoid_recent_days
        )

        logger.info(
            f"[TopicSuggester] Found {len(recent_topics)} recent topics to avoid",
            extra={"recent_count": len(recent_topics)}
        )

        all_topics = []
        news_based_count = 0
        generic_count = 0

        # STEP 1: Check for news-based topics (if enabled)
        if prioritize_news:
            news_topics = await self._get_news_based_topics(
                tags=tags,
                platform=platform,
                count=count,
                recent_topics=recent_topics,
                specific_date=specific_date  # Pass specific date through
            )

            # Filter duplicates
            news_topics = [
                topic for topic in news_topics
                if not self._is_duplicate_topic(topic, recent_topics)
            ]

            all_topics.extend(news_topics)
            news_based_count = len(news_topics)

            logger.info(
                f"[TopicSuggester] Found {news_based_count} news-based topics",
                extra={"news_count": news_based_count}
            )

        # STEP 2: Fill remaining slots with generic thought leadership topics
        remaining_needed = count - len(all_topics)

        if remaining_needed > 0:
            generic_topics = await self._generate_topics_from_tags(
                tags=tags,
                platform=platform,
                count=remaining_needed * 2,  # Generate extra for filtering
                recent_topics=recent_topics
            )

            # Filter duplicates (against both recent AND already selected news topics)
            all_existing = recent_topics + all_topics
            generic_topics = [
                topic for topic in generic_topics
                if not self._is_duplicate_topic(topic, all_existing)
            ]

            # Take only what we need
            generic_topics = generic_topics[:remaining_needed]
            all_topics.extend(generic_topics)
            generic_count = len(generic_topics)

        # Return requested count
        final_topics = all_topics[:count]

        logger.info(
            f"[TopicSuggester] Generated {len(final_topics)} total topics (news: {news_based_count}, generic: {generic_count})",
            extra={
                "project_id": project_id,
                "total": len(final_topics),
                "news_based": news_based_count,
                "generic": generic_count,
                "topics": final_topics
            }
        )

        return final_topics

    async def _get_news_based_topics(
        self,
        tags: List[str],
        platform: str,
        count: int,
        recent_topics: List[str],
        specific_date: Optional[datetime] = None
    ) -> List[str]:
        """
        Get topics based on recent news related to company tags.

        Args:
            tags: Company tags to search news for
            platform: Target platform
            count: Number of topics desired
            recent_topics: Recently used topics to avoid
            specific_date: If provided, query news from this specific date only

        Returns:
            List of news-based topic strings
        """
        try:
            # Check for recent news
            news_items = await self.news_checker.check_recent_news(
                tags=tags,
                days_back=7,
                min_relevance=0.7,
                max_items=count * 2,  # Get extra in case some are filtered
                specific_date=specific_date  # Pass specific date to news checker
            )

            if not news_items:
                logger.info("[TopicSuggester] No recent news found")
                return []

            # Convert news to topics
            topics = self.news_checker.convert_news_to_topics(
                news_items=news_items,
                platform=platform
            )

            logger.info(
                f"[TopicSuggester] Converted {len(news_items)} news items to {len(topics)} topics",
                extra={"news_count": len(news_items), "topic_count": len(topics)}
            )

            return topics[:count]

        except Exception as e:
            logger.error(
                f"[TopicSuggester] Error getting news-based topics: {str(e)}",
                exc_info=True
            )
            return []

    async def _get_company_tags(self, project_id: int) -> List[str]:
        """
        Get company tags from project.

        Args:
            project_id: ID of the project

        Returns:
            List of tag strings
        """
        try:
            supabase = get_supabase()

            result = supabase.table("projects")\
                .select("tags")\
                .eq("id", project_id)\
                .single()\
                .execute()

            if result.data and result.data.get("tags"):
                # Tags are stored as JSON array
                import json
                tags_data = result.data["tags"]

                # Handle both JSON string and Python list
                if isinstance(tags_data, str):
                    tags = json.loads(tags_data)
                else:
                    tags = tags_data

                return tags if isinstance(tags, list) else []

            return []

        except Exception as e:
            logger.error(
                f"[TopicSuggester] Error retrieving company tags: {str(e)}",
                exc_info=True
            )
            return []

    async def _get_recent_topics(
        self,
        project_id: int,
        days_back: int = 30
    ) -> List[str]:
        """
        Get topics used in recent posts to avoid duplicates.

        Args:
            project_id: ID of the project
            days_back: Number of days to look back

        Returns:
            List of recent topics
        """
        try:
            supabase = get_supabase()

            # Calculate cutoff date
            cutoff_date = datetime.utcnow() - timedelta(days=days_back)

            # Get executives for this project
            exec_result = supabase.table("executives")\
                .select("id")\
                .eq("project_id", project_id)\
                .execute()

            if not exec_result.data:
                return []

            executive_ids = [exec["id"] for exec in exec_result.data]

            # Get recent generated posts for these executives
            posts_result = supabase.table("generated_posts")\
                .select("topic")\
                .in_("executive_id", executive_ids)\
                .gte("created_at", cutoff_date.isoformat())\
                .execute()

            topics = [
                post["topic"]
                for post in posts_result.data
                if post.get("topic")
            ] if posts_result.data else []

            return topics

        except Exception as e:
            logger.error(
                f"[TopicSuggester] Error retrieving recent topics: {str(e)}",
                exc_info=True
            )
            return []

    async def _generate_topics_from_tags(
        self,
        tags: List[str],
        platform: str,
        count: int,
        recent_topics: List[str]
    ) -> List[str]:
        """
        Generate topic suggestions using Perplexity based on company tags.

        Args:
            tags: Company tags/themes
            platform: Target platform
            count: Number of topics to generate
            recent_topics: Recently used topics to avoid

        Returns:
            List of suggested topics
        """
        # Select 2-3 random tags to focus on for variety
        focus_tags = random.sample(tags, min(3, len(tags)))

        # Build query for Perplexity
        recent_topics_str = ", ".join(recent_topics[:10]) if recent_topics else "None"

        query = f"""Generate {count} unique, engaging content topics for {platform} posts.

Focus areas: {", ".join(focus_tags)}
Company expertise tags: {", ".join(tags)}

AVOID these recently used topics: {recent_topics_str}

Requirements:
- Topics should be timely and relevant to current trends in these areas
- Mix of thought leadership, industry insights, and practical advice
- {platform}-appropriate style (LinkedIn: professional insights, Twitter: punchy hot takes)
- Each topic should be specific enough to write a detailed post about
- Avoid generic topics like "The future of X" or "Top 5 tips for Y"

Return ONLY a JSON array of topic strings, nothing else. Example format:
["Specific topic 1", "Specific topic 2", "Specific topic 3"]
"""

        try:
            result = self.perplexity.search(query, temperature=0.8)
            content = result["content"].strip()

            # Parse JSON response
            import json

            # Handle markdown code blocks
            if content.startswith("```"):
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

            topics = json.loads(content)

            # Validate that it's a list of strings
            if isinstance(topics, list) and all(isinstance(t, str) for t in topics):
                logger.info(
                    f"[TopicSuggester] Successfully generated {len(topics)} topics from Perplexity",
                    extra={"count": len(topics)}
                )
                return topics[:count]
            else:
                logger.warning(f"[TopicSuggester] Invalid topics format: {topics}")
                return await self._get_fallback_topics(platform, count)

        except json.JSONDecodeError as e:
            logger.warning(
                f"[TopicSuggester] Failed to parse topics JSON: {str(e)}",
                extra={"content": content}
            )
            return await self._get_fallback_topics(platform, count)

        except Exception as e:
            logger.error(
                f"[TopicSuggester] Error generating topics: {str(e)}",
                exc_info=True
            )
            return await self._get_fallback_topics(platform, count)

    async def _get_fallback_topics(
        self,
        platform: str,
        count: int
    ) -> List[str]:
        """
        Generate fallback topics if Perplexity fails.

        Args:
            platform: Target platform
            count: Number of topics needed

        Returns:
            List of generic fallback topics
        """
        if platform == "linkedin":
            fallback_pool = [
                "Lessons learned from scaling our business this year",
                "The biggest challenge facing our industry right now",
                "Why traditional approaches to innovation are failing",
                "What I'm changing about my leadership style in 2025",
                "The skill that matters most in today's market",
                "Unpopular opinion: What everyone gets wrong about growth",
                "The metrics we stopped tracking (and why)",
                "How we're thinking about AI integration differently",
                "The talent strategy that's actually working for us",
                "Why I'm optimistic about the next 12 months"
            ]
        else:  # Twitter
            fallback_pool = [
                "The biggest myth about our industry",
                "Hot take: why conventional wisdom is wrong",
                "The one thing everyone should stop doing",
                "Prediction: what changes in the next 6 months",
                "The underrated skill no one talks about",
                "Why most advice on growth is useless",
                "The metric that actually matters",
                "What I'm seeing that others aren't",
                "The uncomfortable truth about innovation",
                "Why timing matters more than talent"
            ]

        # Randomize and return requested count
        random.shuffle(fallback_pool)
        return fallback_pool[:count]

    def _is_duplicate_topic(self, topic: str, recent_topics: List[str]) -> bool:
        """
        Check if a topic is too similar to recently used topics.

        Args:
            topic: Topic to check
            recent_topics: List of recent topics

        Returns:
            True if topic is a duplicate
        """
        topic_lower = topic.lower()

        for recent in recent_topics:
            recent_lower = recent.lower()

            # Exact match
            if topic_lower == recent_lower:
                return True

            # High similarity (share many words)
            topic_words = set(topic_lower.split())
            recent_words = set(recent_lower.split())

            # Remove common words
            stop_words = {"the", "a", "an", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "by"}
            topic_words -= stop_words
            recent_words -= stop_words

            if len(topic_words) > 0 and len(recent_words) > 0:
                # Calculate overlap
                overlap = len(topic_words & recent_words) / max(len(topic_words), len(recent_words))

                # If > 60% overlap, consider it a duplicate
                if overlap > 0.6:
                    return True

        return False
