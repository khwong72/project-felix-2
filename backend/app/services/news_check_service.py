"""
News Check Service - Fetches recent news using Perplexity API.

Uses Perplexity to search for recent news and developments related to company tags.
Returns structured news items that can be used for content generation.
"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from app.services.perplexity_service import PerplexityService
from app.core.logging import logger
import json


class NewsCheckService:
    """
    Service for checking recent news related to company topics/tags.
    """

    def __init__(self):
        self.perplexity = PerplexityService()

    async def check_recent_news(
        self,
        tags: List[str],
        days_back: int = 7,
        min_relevance: float = 0.7,
        max_items: int = 10,
        specific_date: Optional[datetime] = None
    ) -> List[Dict[str, Any]]:
        """
        Check for recent news related to company tags.

        Args:
            tags: Company tags/topics to search for
            days_back: How many days back to search (default: 7) - ignored if specific_date is provided
            min_relevance: Minimum relevance score (0-1) to include
            max_items: Maximum number of news items to return
            specific_date: If provided, query news ONLY from this specific date (overrides days_back)

        Returns:
            List of news items with structure:
            {
                "headline": str,
                "summary": str,
                "date": str (ISO format),
                "relevance_score": float (0-1),
                "tags": List[str],
                "source": str (optional)
            }
        """
        logger.info(
            f"[NewsCheck] Checking news for tags: {', '.join(tags[:5])}...",
            extra={"tags": tags, "days_back": days_back}
        )

        if not tags:
            logger.warning("[NewsCheck] No tags provided for news check")
            return []

        try:
            # Build Perplexity query
            query = self._build_news_query(tags, days_back, specific_date)

            # Call Perplexity API
            result = self.perplexity.search(query, temperature=0.3)
            content = result["content"].strip()

            # Parse JSON response
            news_items = self._parse_news_response(content)

            # Filter by relevance
            filtered_items = [
                item for item in news_items
                if item.get("relevance_score", 0) >= min_relevance
            ]

            # Sort by relevance and date
            filtered_items.sort(
                key=lambda x: (x.get("relevance_score", 0), x.get("date", "")),
                reverse=True
            )

            # Limit results
            final_items = filtered_items[:max_items]

            logger.info(
                f"[NewsCheck] Found {len(final_items)} relevant news items (from {len(news_items)} total)",
                extra={
                    "total_found": len(news_items),
                    "after_filter": len(filtered_items),
                    "returned": len(final_items)
                }
            )

            return final_items

        except Exception as e:
            logger.error(
                f"[NewsCheck] Error checking news: {str(e)}",
                exc_info=True
            )
            return []

    def _build_news_query(self, tags: List[str], days_back: int, specific_date: Optional[datetime] = None) -> str:
        """
        Build Perplexity query for news search.

        Args:
            tags: Company tags/topics
            days_back: Number of days to look back
            specific_date: If provided, query ONLY this specific date

        Returns:
            Query string for Perplexity
        """
        # Format tags for query
        tags_str = ", ".join(tags[:8])  # Use up to 8 tags to avoid query length issues

        # Build time range based on specific_date or days_back
        if specific_date:
            # Query ONLY the specific date
            date_str = specific_date.strftime('%B %d, %Y')
            time_range = f"ONLY from {date_str}. Focus exclusively on news published on this specific date."
        else:
            # Query range of days
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=days_back)
            time_range = f"Between {start_date.strftime('%B %d, %Y')} and {end_date.strftime('%B %d, %Y')} (last {days_back} days only)."

        query = f"""Search for significant news, announcements, developments, and industry updates related to:
{tags_str}

Time range: {time_range}

Focus on:
- Major industry announcements and product launches
- Regulatory changes and policy updates
- Market trends and significant events
- Technology breakthroughs and innovations
- Company news and executive moves
- Funding rounds and M&A activity

Return ONLY newsworthy items that would be relevant for an industry executive to comment on.

Return as a JSON array with this exact structure:
[
  {{
    "headline": "Clear, concise headline",
    "summary": "2-3 sentence summary of the news",
    "date": "YYYY-MM-DD",
    "relevance_score": 0.95,
    "tags": ["tag1", "tag2"],
    "source": "Source name or URL (if available)"
  }}
]

If no significant news is found, return an empty array: []

Return ONLY the JSON array, no other text."""

        return query

    def _parse_news_response(self, content: str) -> List[Dict[str, Any]]:
        """
        Parse Perplexity response into structured news items.

        Args:
            content: Raw response from Perplexity

        Returns:
            List of parsed news items
        """
        try:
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

            # Parse JSON
            news_items = json.loads(content)

            # Validate structure
            if not isinstance(news_items, list):
                logger.warning(f"[NewsCheck] Response is not a list: {type(news_items)}")
                return []

            # Validate each item has required fields
            validated_items = []
            for item in news_items:
                if isinstance(item, dict) and "headline" in item and "summary" in item:
                    # Ensure relevance_score is present
                    if "relevance_score" not in item:
                        item["relevance_score"] = 0.8  # Default relevance

                    # Ensure date is present
                    if "date" not in item:
                        item["date"] = datetime.utcnow().isoformat()

                    # Ensure tags is a list
                    if "tags" not in item or not isinstance(item["tags"], list):
                        item["tags"] = []

                    validated_items.append(item)
                else:
                    logger.warning(f"[NewsCheck] Invalid news item structure: {item}")

            return validated_items

        except json.JSONDecodeError as e:
            logger.warning(
                f"[NewsCheck] Failed to parse JSON response: {str(e)}",
                extra={"content_preview": content[:200]}
            )
            return []
        except Exception as e:
            logger.error(
                f"[NewsCheck] Error parsing news response: {str(e)}",
                exc_info=True
            )
            return []

    def convert_news_to_topics(
        self,
        news_items: List[Dict[str, Any]],
        platform: str = "linkedin"
    ) -> List[str]:
        """
        Convert news items into post topics.

        Args:
            news_items: List of news items from check_recent_news()
            platform: Target platform (linkedin or twitter)

        Returns:
            List of topic strings suitable for content generation
        """
        topics = []

        for item in news_items:
            headline = item.get("headline", "")
            summary = item.get("summary", "")

            if not headline:
                continue

            # Create platform-appropriate topic
            if platform == "linkedin":
                # LinkedIn: more analytical, professional angle
                topic = f"Analysis: {headline} - what this means for the industry"
            else:  # Twitter
                # Twitter: more direct, punchy take
                topic = f"Hot take on: {headline}"

            topics.append(topic)

        logger.info(
            f"[NewsCheck] Converted {len(news_items)} news items to {len(topics)} topics",
            extra={"platform": platform, "count": len(topics)}
        )

        return topics
