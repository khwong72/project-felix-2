"""
News Service - Fetch recent industry news using NewsAPI.org
"""
import os
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import httpx
from app.core.logging import logger


class NewsService:
    """
    Service for fetching recent industry news to provide current context for content generation.
    Uses NewsAPI.org (https://newsapi.org/)
    """

    def __init__(self):
        self.api_key = os.getenv("NEWS_API_KEY")
        self.base_url = "https://newsapi.org/v2"

        if not self.api_key:
            logger.warning("[NewsService] NEWS_API_KEY not found in environment variables")

    async def get_recent_news(
        self,
        topic: str,
        industry: Optional[str] = None,
        days_back: int = 7,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Fetch recent news articles related to a topic.

        Args:
            topic: The topic to search for
            industry: Optional industry filter (e.g., "technology", "finance")
            days_back: How many days back to search (default: 7)
            limit: Maximum number of articles to return (default: 5, max: 10)

        Returns:
            List of dicts with news article data:
            - title (str): Article title
            - description (str): Article description
            - url (str): Article URL
            - source (str): News source name
            - published_at (str): Publication date
            - content (str): Article content snippet
        """
        if not self.api_key:
            logger.warning("[NewsService] Cannot fetch news: API key not configured")
            return []

        try:
            # Build search query
            query = topic
            if industry:
                query = f"{topic} AND {industry}"

            # Calculate date range
            from_date = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%d")

            # Build request parameters
            params = {
                "q": query,
                "from": from_date,
                "sortBy": "relevancy",
                "language": "en",
                "pageSize": min(limit, 10),  # NewsAPI max is 100, but we limit to 10
                "apiKey": self.api_key
            }

            logger.info(
                f"[NewsService] Fetching news articles",
                extra={"topic": topic, "industry": industry, "days_back": days_back}
            )

            # Make API request
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/everything",
                    params=params,
                    timeout=10.0
                )
                response.raise_for_status()
                data = response.json()

            # Parse response
            if data.get("status") != "ok":
                logger.error(
                    f"[NewsService] API returned error status: {data.get('message')}",
                    extra={"status": data.get("status")}
                )
                return []

            articles = data.get("articles", [])

            # Format articles
            formatted_articles = []
            for article in articles[:limit]:
                formatted_articles.append({
                    "title": article.get("title", ""),
                    "description": article.get("description", ""),
                    "url": article.get("url", ""),
                    "source": article.get("source", {}).get("name", "Unknown"),
                    "published_at": article.get("publishedAt", ""),
                    "content": article.get("content", ""),
                })

            logger.info(
                f"[NewsService] Retrieved {len(formatted_articles)} news articles",
                extra={"count": len(formatted_articles)}
            )

            return formatted_articles

        except httpx.HTTPStatusError as e:
            logger.error(
                f"[NewsService] HTTP error fetching news: {e.response.status_code}",
                exc_info=True
            )
            return []
        except httpx.RequestError as e:
            logger.error(
                f"[NewsService] Request error fetching news: {str(e)}",
                exc_info=True
            )
            return []
        except Exception as e:
            logger.error(
                f"[NewsService] Unexpected error fetching news: {str(e)}",
                exc_info=True
            )
            return []

    async def get_trending_topics(
        self,
        category: Optional[str] = None,
        country: str = "us",
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Fetch trending news headlines by category.

        Args:
            category: Optional category filter (business, technology, science, etc.)
            country: Country code (default: "us")
            limit: Maximum number of headlines to return

        Returns:
            List of dicts with headline data
        """
        if not self.api_key:
            logger.warning("[NewsService] Cannot fetch trending topics: API key not configured")
            return []

        try:
            # Build request parameters
            params = {
                "country": country,
                "pageSize": min(limit, 10),
                "apiKey": self.api_key
            }

            if category:
                params["category"] = category

            logger.info(
                f"[NewsService] Fetching trending topics",
                extra={"category": category, "country": country}
            )

            # Make API request
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{self.base_url}/top-headlines",
                    params=params,
                    timeout=10.0
                )
                response.raise_for_status()
                data = response.json()

            # Parse response
            if data.get("status") != "ok":
                logger.error(
                    f"[NewsService] API returned error status: {data.get('message')}",
                    extra={"status": data.get("status")}
                )
                return []

            articles = data.get("articles", [])

            # Format articles
            formatted_articles = []
            for article in articles[:limit]:
                formatted_articles.append({
                    "title": article.get("title", ""),
                    "description": article.get("description", ""),
                    "url": article.get("url", ""),
                    "source": article.get("source", {}).get("name", "Unknown"),
                    "published_at": article.get("publishedAt", ""),
                })

            logger.info(
                f"[NewsService] Retrieved {len(formatted_articles)} trending topics",
                extra={"count": len(formatted_articles)}
            )

            return formatted_articles

        except Exception as e:
            logger.error(
                f"[NewsService] Error fetching trending topics: {str(e)}",
                exc_info=True
            )
            return []


# Global instance
news_service = NewsService()
