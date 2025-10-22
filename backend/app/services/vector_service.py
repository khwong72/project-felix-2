"""
Vector Service - Retrieve similar posts using RAG (pgvector).
"""
from typing import List, Dict, Any, Optional
from app.core.supabase import get_supabase
from app.core.logging import logger


class VectorService:
    """
    Service for retrieving similar sample posts for RAG context.
    """

    @staticmethod
    async def get_similar_posts(executive_id: int, limit: int = 15) -> List[str]:
        """
        Get similar sample posts from this executive for voice matching.

        For MVP: Just return all sample posts for the executive.
        Phase 2: Use pgvector for semantic similarity search.

        Args:
            executive_id: UUID of the executive
            limit: Maximum number of posts to return (default: 15, increased for better voice analysis)

        Returns:
            List of sample post content strings
        """
        try:
            logger.info(
                f"[VectorService] Retrieving sample posts for executive",
                extra={"executive_id": str(executive_id)},
            )

            supabase = get_supabase()

            # Query sample posts for this executive (table is named executive_posts)
            result = supabase.table("executive_posts")\
                .select("content")\
                .eq("executive_id", executive_id)\
                .order("posted_date", desc=True)\
                .limit(limit)\
                .execute()

            if not result.data:
                logger.info(
                    "[VectorService] No sample posts found for executive",
                    extra={"executive_id": str(executive_id)},
                )
                return []

            posts = [post["content"] for post in result.data if post.get("content")]

            logger.info(
                f"[VectorService] Retrieved {len(posts)} sample posts",
                extra={"executive_id": str(executive_id), "count": len(posts)},
            )

            return posts

        except Exception as e:
            logger.error(
                f"[VectorService] Failed to retrieve sample posts: {str(e)}",
                exc_info=True,
            )
            # Return empty list on error (graceful degradation)
            return []

    @staticmethod
    async def get_competitor_patterns(project_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get competitor posts to analyze style differences and patterns.

        For MVP: Returns recent competitor posts with style analysis.
        Phase 2: Use semantic search to find competitors similar to the topic.

        Args:
            project_id: ID of the project
            limit: Maximum number of competitor posts to return

        Returns:
            List of dicts with competitor post data including:
            - content (str): Post content
            - competitor_name (str): Name of the competitor
            - company_name (str): Competitor's company
            - style_analysis (dict): Analyzed style patterns
            - posted_date (str): When the post was published
        """
        try:
            logger.info(
                f"[VectorService] Retrieving competitor patterns for project",
                extra={"project_id": project_id},
            )

            supabase = get_supabase()

            # First, get active competitor IDs for this project
            competitors_result = supabase.table("competitors")\
                .select("id")\
                .eq("project_id", project_id)\
                .eq("is_active", True)\
                .execute()

            if not competitors_result.data:
                logger.info(
                    "[VectorService] No active competitors found for project",
                    extra={"project_id": project_id},
                )
                return []

            competitor_ids = [c["id"] for c in competitors_result.data]

            # Then get competitor posts for those IDs
            result = supabase.table("competitor_posts")\
                .select("content, posted_date, style_analysis, competitor_id, competitors(name, company_name)")\
                .in_("competitor_id", competitor_ids)\
                .order("posted_date", desc=True)\
                .limit(limit)\
                .execute()

            if not result.data:
                logger.info(
                    "[VectorService] No competitor posts found for project",
                    extra={"project_id": project_id},
                )
                return []

            # Format the response
            competitor_data = []
            for post in result.data:
                if post.get("content") and post.get("competitors"):
                    competitor_data.append({
                        "content": post["content"],
                        "competitor_name": post["competitors"]["name"],
                        "company_name": post["competitors"].get("company_name", "Unknown"),
                        "style_analysis": post.get("style_analysis", {}),
                        "posted_date": post.get("posted_date"),
                    })

            logger.info(
                f"[VectorService] Retrieved {len(competitor_data)} competitor posts",
                extra={"project_id": project_id, "count": len(competitor_data)},
            )

            return competitor_data

        except Exception as e:
            logger.error(
                f"[VectorService] Failed to retrieve competitor patterns: {str(e)}",
                exc_info=True,
            )
            # Return empty list on error (graceful degradation)
            return []

    @staticmethod
    async def get_company_assets(
        project_id: int,
        topic: Optional[str] = None,
        asset_types: Optional[List[str]] = None,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Get relevant company assets (white papers, case studies, etc.) for RAG context.

        For MVP: Returns assets filtered by keywords if topic provided.
        Phase 2: Use semantic search for better relevance matching.

        Args:
            project_id: ID of the project
            topic: Optional topic to filter assets by keyword relevance
            asset_types: Optional list of asset types to filter by
            limit: Maximum number of assets to return

        Returns:
            List of dicts with company asset data including:
            - title (str): Asset title
            - asset_type (str): Type of asset
            - content (str): Asset content/summary
            - url (str): Optional URL to full asset
            - keywords (list): Relevant keywords
            - metadata (dict): Additional metadata
        """
        try:
            logger.info(
                f"[VectorService] Retrieving company assets for project",
                extra={"project_id": project_id, "topic": topic, "asset_types": asset_types},
            )

            supabase = get_supabase()

            # Build query
            query = supabase.table("company_assets")\
                .select("title, asset_type, content, url, keywords, metadata")\
                .eq("project_id", project_id)\
                .eq("is_active", True)

            # Filter by asset types if specified
            if asset_types:
                query = query.in_("asset_type", asset_types)

            # For MVP: If topic provided, do basic keyword filtering on the client side
            # Phase 2: Use pgvector for semantic similarity
            query = query.limit(limit * 2 if topic else limit)  # Get more if we'll filter

            result = query.execute()

            if not result.data:
                logger.info(
                    "[VectorService] No company assets found for project",
                    extra={"project_id": project_id},
                )
                return []

            assets = result.data

            # If topic provided, filter by keyword relevance (basic MVP approach)
            if topic:
                topic_words = set(topic.lower().split())
                scored_assets = []

                for asset in assets:
                    keywords = asset.get("keywords", [])
                    if keywords:
                        # Calculate simple relevance score
                        keyword_words = set(k.lower() for k in keywords)
                        score = len(topic_words.intersection(keyword_words))
                        if score > 0:
                            scored_assets.append((score, asset))

                # Sort by score and take top results
                scored_assets.sort(reverse=True, key=lambda x: x[0])
                assets = [asset for _, asset in scored_assets[:limit]]
            else:
                assets = assets[:limit]

            logger.info(
                f"[VectorService] Retrieved {len(assets)} company assets",
                extra={"project_id": project_id, "count": len(assets)},
            )

            return assets

        except Exception as e:
            logger.error(
                f"[VectorService] Failed to retrieve company assets: {str(e)}",
                exc_info=True,
            )
            # Return empty list on error (graceful degradation)
            return []
