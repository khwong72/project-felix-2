"""
Apify API Service - Handles LinkedIn post scraping via Apify.
"""
import httpx
import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime
from app.core.config import settings
from app.core.logging import logger


class ApifyService:
    """Service for interacting with Apify API for social media post scraping (LinkedIn, Twitter/X)."""

    def __init__(self):
        self.api_token = settings.APIFY_API_TOKEN
        self.base_url = "https://api.apify.com/v2"
        # Switched from apimaestro/linkedin-profile-posts (LQQIXN9Othf8f7R5n) - was broken
        # New actor: harvestapi~linkedin-profile-posts - more reliable
        # Note: Apify API uses tilde (~) not slash (/) for actor references
        self.linkedin_actor_id = "harvestapi~linkedin-profile-posts"
        # Twitter actor for scraping user tweets
        self.twitter_actor_id = "apidojo~tweet-scraper"

    async def scrape_linkedin_posts(
        self,
        linkedin_url: str,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Scrape LinkedIn posts from a profile URL using Apify.

        Args:
            linkedin_url: LinkedIn profile URL
            limit: Maximum number of posts to scrape (default: 20)

        Returns:
            List of posts with content, date, and engagement metrics
        """
        logger.info(f"[ApifyService] Starting LinkedIn scrape for: {linkedin_url}")

        try:
            # Step 1: Start the scraping actor
            run_id = await self._start_scraping_actor(linkedin_url, limit)

            # Step 2: Wait for the actor to complete
            results = await self._wait_for_completion(run_id)

            # Step 3: Parse and return posts (pass linkedin_url for author verification)
            posts = self._parse_apify_results(results, linkedin_url)

            logger.info(
                f"[ApifyService] Successfully scraped {len(posts)} posts",
                extra={"linkedin_url": linkedin_url, "post_count": len(posts)}
            )

            return posts

        except Exception as e:
            logger.error(
                f"[ApifyService] Failed to scrape LinkedIn posts: {str(e)}",
                exc_info=True
            )
            raise

    async def scrape_twitter_posts(
        self,
        twitter_url: str,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        Scrape Twitter/X posts from a profile URL using Apify.

        Args:
            twitter_url: Twitter/X profile URL or username
            limit: Maximum number of tweets to scrape (default: 20)

        Returns:
            List of tweets with content, date, and engagement metrics
        """
        logger.info(f"[ApifyService] Starting Twitter scrape for: {twitter_url}")

        try:
            # Step 1: Start the scraping actor
            run_id = await self._start_twitter_scraping_actor(twitter_url, limit)

            # Step 2: Wait for the actor to complete
            results = await self._wait_for_completion(run_id)

            # Step 3: Parse and return tweets
            tweets = self._parse_twitter_results(results)

            logger.info(
                f"[ApifyService] Successfully scraped {len(tweets)} tweets",
                extra={"twitter_url": twitter_url, "tweet_count": len(tweets)}
            )

            return tweets

        except Exception as e:
            logger.error(
                f"[ApifyService] Failed to scrape Twitter posts: {str(e)}",
                exc_info=True
            )
            raise

    async def _start_scraping_actor(
        self,
        linkedin_url: str,
        limit: int
    ) -> str:
        """
        Start the Apify actor and return the run ID.

        Args:
            linkedin_url: LinkedIn profile URL
            limit: Maximum posts to scrape

        Returns:
            Run ID for tracking the scraping job
        """
        try:
            headers = {
                "Content-Type": "application/json"
            }

            # Payload format for harvestapi/linkedin-profile-posts actor
            # Uses "profileUrls" instead of "urls"
            payload = {
                "profileUrls": [linkedin_url],
                "maxPosts": limit
            }

            # Log the exact URL being sent to Apify
            logger.info(
                f"[ApifyService] Sending to Apify (HarvestAPI): URL={linkedin_url}, maxPosts={limit}",
                extra={"linkedin_url": linkedin_url, "payload": payload, "actor": self.linkedin_actor_id}
            )

            url = f"{self.base_url}/acts/{self.linkedin_actor_id}/runs?token={self.api_token}"

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, headers=headers, json=payload)
                response.raise_for_status()

            data = response.json()
            run_id = data["data"]["id"]

            logger.info(f"[ApifyService] Started scraping job: {run_id}")
            return run_id

        except httpx.HTTPStatusError as e:
            logger.error(
                f"[ApifyService] HTTP error starting actor: {e.response.status_code} - {e.response.text}"
            )
            raise Exception(f"Failed to start Apify scraper: {e.response.status_code}")

        except Exception as e:
            logger.error(f"[ApifyService] Error starting actor: {str(e)}", exc_info=True)
            raise

    async def _wait_for_completion(
        self,
        run_id: str,
        max_wait_seconds: int = 300,  # 5 minutes
        poll_interval: int = 5
    ) -> Dict[str, Any]:
        """
        Poll the actor run until it completes or times out.

        Args:
            run_id: The run ID to monitor
            max_wait_seconds: Maximum time to wait (default: 300s)
            poll_interval: Seconds between status checks (default: 5s)

        Returns:
            Scraping results
        """
        start_time = asyncio.get_event_loop().time()

        while True:
            # Check timeout
            elapsed = asyncio.get_event_loop().time() - start_time
            if elapsed > max_wait_seconds:
                raise Exception(f"Scraping timeout after {max_wait_seconds}s")

            # Check status
            status = await self.get_scraper_status(run_id)

            if status == "SUCCEEDED":
                # Get results
                return await self._get_run_results(run_id)

            elif status == "FAILED":
                raise Exception("Scraping job failed")

            elif status == "RUNNING":
                # Still running, wait and check again
                await asyncio.sleep(poll_interval)
                continue

            else:
                # Unknown status
                logger.warning(f"[ApifyService] Unknown status: {status}")
                await asyncio.sleep(poll_interval)

    async def get_scraper_status(self, run_id: str) -> str:
        """
        Get the status of a scraping job.

        Args:
            run_id: The run ID to check

        Returns:
            Status string: "RUNNING", "SUCCEEDED", "FAILED", etc.
        """
        try:
            url = f"{self.base_url}/actor-runs/{run_id}?token={self.api_token}"

            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url)
                response.raise_for_status()

            data = response.json()
            status = data["data"]["status"]

            return status

        except Exception as e:
            logger.error(f"[ApifyService] Error getting status: {str(e)}")
            raise

    async def _get_run_results(self, run_id: str) -> Dict[str, Any]:
        """
        Get the results of a completed scraping job.

        Args:
            run_id: The run ID

        Returns:
            Results data
        """
        try:
            url = f"{self.base_url}/actor-runs/{run_id}/dataset/items?token={self.api_token}"

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(url)
                response.raise_for_status()

            results = response.json()
            return results

        except Exception as e:
            logger.error(f"[ApifyService] Error getting results: {str(e)}")
            raise

    def _parse_apify_results(self, results: List[Dict[str, Any]], linkedin_url: str = None) -> List[Dict[str, Any]]:
        """
        Parse raw Apify results into clean post objects with enhanced repost filtering.

        Args:
            results: Raw results from Apify
            linkedin_url: LinkedIn profile URL being scraped (for author verification)

        Returns:
            List of cleaned post objects (original posts only, no reposts)
        """
        posts = []

        # Tracking metrics for filtering effectiveness
        total_items = len(results)
        filtered_reshare_metadata = 0
        filtered_activity_type = 0
        filtered_author_mismatch = 0
        filtered_text_pattern = 0
        filtered_structure = 0
        filtered_short = 0

        try:
            logger.info(f"[ApifyService] Parsing {total_items} result items from Apify")

            # Log first result item to see structure
            if results and len(results) > 0:
                first_item = results[0]
                logger.info(
                    f"[ApifyService] First result item structure: {list(first_item.keys())}",
                    extra={"sample_keys": list(first_item.keys()), "actor": self.linkedin_actor_id}
                )
                # Log a sample to help debug data format
                logger.debug(f"[ApifyService] Sample item: {first_item}")

            # Parse posts - both actors return posts as flat objects
            # Each result item IS a post, not a profile with nested posts
            for idx, item in enumerate(results):
                try:
                    # Check if this is a reshared/reposted post (skip those - we only want original posts)
                    # Different actors use different field names for reposts
                    is_reshared = (
                        item.get("reshared_post") or
                        item.get("isReshare") or
                        item.get("is_reshare") or
                        item.get("resharedPost") or
                        item.get("isRepost") or
                        item.get("is_repost") or
                        item.get("type") == "reshare" or
                        item.get("type") == "repost" or
                        item.get("postType") == "reshare" or
                        item.get("postType") == "repost" or
                        # Check if there's an original author (indicates repost)
                        item.get("originalAuthor") or
                        item.get("original_author") or
                        item.get("resharedFrom") or
                        # Check for reshare in the content itself
                        bool(item.get("reshareContext"))
                    )

                    if is_reshared:
                        filtered_reshare_metadata += 1
                        logger.info(
                            f"[ApifyService] Filtering out repost/reshare {idx + 1} (metadata check)",
                            extra={"item_keys": list(item.keys())}
                        )
                        continue

                    # NEW: Check activity type (some actors provide explicit activity classification)
                    activity_type = item.get("activityType") or item.get("activity") or item.get("postActivityType")
                    if activity_type:
                        activity_lower = str(activity_type).lower()
                        if activity_lower in ["reshare", "share", "repost", "shared"]:
                            filtered_activity_type += 1
                            logger.info(
                                f"[ApifyService] Filtering out post {idx + 1} (activity type: {activity_type})"
                            )
                            continue

                    # NEW: Author verification - ensure post author matches profile being scraped
                    if linkedin_url:
                        # Extract profile identifier from URL (last segment after /in/)
                        url_parts = linkedin_url.rstrip('/').split('/')
                        profile_id = url_parts[-1] if len(url_parts) > 0 else None

                        # Check various author fields
                        post_author = (
                            item.get("author") or
                            item.get("authorName") or
                            item.get("authorUrl") or
                            item.get("authorProfileUrl") or
                            item.get("profileUrl") or
                            ""
                        )

                        # If we have author info and it doesn't match the target profile, skip it
                        if post_author and profile_id:
                            post_author_str = str(post_author).lower()
                            profile_id_lower = profile_id.lower()

                            # Check if profile ID is NOT in the author field
                            if profile_id_lower not in post_author_str:
                                filtered_author_mismatch += 1
                                logger.info(
                                    f"[ApifyService] Filtering out post {idx + 1} (author mismatch: expected {profile_id}, got {post_author})"
                                )
                                continue

                    # Extract post text (different actors may use different field names)
                    content = (
                        item.get("text") or
                        item.get("content") or
                        item.get("postText") or
                        item.get("description") or
                        ""
                    ).strip()

                    if not content or len(content) < 50:
                        filtered_short += 1
                        logger.debug(f"[ApifyService] Skipping short/empty post {idx}: {len(content)} chars")
                        continue

                    # Enhanced text-based repost detection (fallback if metadata doesn't catch it)
                    content_lower = content.lower()

                    # Expanded list of LinkedIn-specific repost indicators
                    repost_indicators = [
                        "reposted this",
                        "shared this",
                        "reshared this",
                        "reposted by",
                        "shared by",
                        "reposted •",  # LinkedIn uses bullet separator
                        "thoughts on this",  # Common repost commentary pattern
                        "💭 thoughts",
                        "my thoughts on",
                        "commenting on this",
                    ]

                    # Check first 200 chars (increased from 150 for better detection)
                    content_start = content_lower[:200]
                    if any(indicator in content_start for indicator in repost_indicators):
                        filtered_text_pattern += 1
                        logger.info(
                            f"[ApifyService] Filtering out repost {idx + 1} (text pattern detected)",
                            extra={"content_preview": content[:100]}
                        )
                        continue

                    # NEW: Content structure analysis - detect reshare separators and quote blocks
                    # LinkedIn adds horizontal separators between commentary and reshared content
                    has_separator = (
                        "\n—\n" in content or  # Em dash separator
                        "\n---\n" in content or  # Triple dash
                        "\n___\n" in content or  # Triple underscore
                        "\n–\n" in content  # En dash
                    )

                    # Check if post starts with a quote (often indicates reshare with commentary)
                    starts_with_quote = content.strip().startswith('"') or content.strip().startswith('"')

                    # If both indicators present, very likely a repost with commentary
                    if has_separator and starts_with_quote:
                        filtered_structure += 1
                        logger.info(
                            f"[ApifyService] Filtering out post {idx + 1} (structure indicates reshare with commentary)"
                        )
                        continue

                    # Also filter if separator appears very early (within first 300 chars) - likely short commentary on reshare
                    if has_separator:
                        first_separator_pos = min(
                            content.find("\n—\n") if "\n—\n" in content else 999999,
                            content.find("\n---\n") if "\n---\n" in content else 999999,
                            content.find("\n___\n") if "\n___\n" in content else 999999,
                            content.find("\n–\n") if "\n–\n" in content else 999999,
                        )
                        if first_separator_pos < 300:
                            filtered_structure += 1
                            logger.info(
                                f"[ApifyService] Filtering out post {idx + 1} (early separator at position {first_separator_pos} indicates reshare)"
                            )
                            continue

                    # Parse date - different actors use different field names
                    posted_at_data = item.get("posted_at") or item.get("postedAt") or item.get("date") or item.get("publishedDate")
                    date_str = None
                    if isinstance(posted_at_data, dict):
                        date_str = posted_at_data.get("date") or posted_at_data.get("timestamp")
                    elif isinstance(posted_at_data, str):
                        date_str = posted_at_data

                    posted_date = self._parse_date(date_str)

                    # Extract engagement metrics - different actors use different field names
                    stats = item.get("stats", {})
                    engagement_data = item.get("engagement", {})

                    engagement = {
                        "likes": (
                            stats.get("num_likes") or stats.get("likes") or
                            engagement_data.get("likes") or
                            item.get("likes") or
                            item.get("numLikes") or 0
                        ),
                        "comments": (
                            stats.get("num_comments") or stats.get("comments") or
                            engagement_data.get("comments") or
                            item.get("comments") or
                            item.get("numComments") or 0
                        ),
                        "shares": (
                            stats.get("num_shares") or stats.get("reposts") or stats.get("shares") or
                            engagement_data.get("shares") or engagement_data.get("reposts") or
                            item.get("shares") or item.get("reposts") or
                            item.get("numShares") or 0
                        )
                    }

                    post = {
                        "content": content,
                        "posted_date": posted_date,
                        "engagement_metrics": engagement,
                        "platform": "linkedin"
                    }

                    posts.append(post)
                    logger.debug(f"[ApifyService] Successfully parsed post {idx + 1}: {content[:50]}...")

                except Exception as parse_error:
                    logger.warning(f"[ApifyService] Failed to parse item {idx}: {str(parse_error)}")
                    continue

            # Log comprehensive filtering statistics
            total_filtered = (
                filtered_reshare_metadata +
                filtered_activity_type +
                filtered_author_mismatch +
                filtered_text_pattern +
                filtered_structure +
                filtered_short
            )

            filter_percentage = (total_filtered / total_items * 100) if total_items > 0 else 0

            logger.info(
                f"[ApifyService] ✅ Parsing complete: {len(posts)} original posts kept from {total_items} items",
                extra={
                    "kept_posts": len(posts),
                    "total_items": total_items,
                    "total_filtered": total_filtered,
                    "filter_percentage": round(filter_percentage, 1),
                }
            )

            # Log detailed filtering breakdown if anything was filtered
            if total_filtered > 0:
                logger.info(
                    f"[ApifyService] 🔍 Filtering breakdown ({total_filtered} filtered, {filter_percentage:.1f}%):\n"
                    f"  • Reshare metadata: {filtered_reshare_metadata}\n"
                    f"  • Activity type: {filtered_activity_type}\n"
                    f"  • Author mismatch: {filtered_author_mismatch}\n"
                    f"  • Text patterns: {filtered_text_pattern}\n"
                    f"  • Content structure: {filtered_structure}\n"
                    f"  • Short/empty: {filtered_short}"
                )

            return posts

        except Exception as e:
            logger.error(f"[ApifyService] Error parsing results: {str(e)}", exc_info=True)
            # Return what we have so far
            return posts

    def _parse_date(self, date_str: Optional[str]) -> Optional[datetime]:
        """
        Parse date string to datetime object.

        Args:
            date_str: Date string from Apify

        Returns:
            Datetime object or None
        """
        if not date_str:
            return None

        try:
            # Try ISO format
            return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
        except:
            try:
                # Try other common formats
                return datetime.strptime(date_str, "%Y-%m-%d")
            except:
                logger.warning(f"[ApifyService] Could not parse date: {date_str}")
                return None

    async def _start_twitter_scraping_actor(
        self,
        twitter_url: str,
        limit: int
    ) -> str:
        """
        Start the Twitter Apify actor and return the run ID.

        Args:
            twitter_url: Twitter profile URL or username
            limit: Maximum tweets to scrape

        Returns:
            Run ID for tracking the scraping job
        """
        try:
            headers = {
                "Content-Type": "application/json"
            }

            # Extract username from URL if needed
            username = twitter_url
            if "twitter.com/" in twitter_url or "x.com/" in twitter_url:
                # Extract username from URL
                parts = twitter_url.rstrip('/').split('/')
                username = parts[-1] if parts else twitter_url

            # Payload format for apidojo/tweet-scraper actor
            payload = {
                "searchTerms": [f"from:{username}"],
                "maxTweets": limit,
                "onlyTweets": True,  # Exclude replies
                "onlyOriginalTweets": True  # Exclude retweets
            }

            logger.info(
                f"[ApifyService] Sending to Apify (Twitter): username={username}, maxTweets={limit}",
                extra={"twitter_url": twitter_url, "payload": payload, "actor": self.twitter_actor_id}
            )

            url = f"{self.base_url}/acts/{self.twitter_actor_id}/runs?token={self.api_token}"

            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, headers=headers, json=payload)
                response.raise_for_status()

            data = response.json()
            run_id = data["data"]["id"]

            logger.info(f"[ApifyService] Started Twitter scraping job: {run_id}")
            return run_id

        except httpx.HTTPStatusError as e:
            logger.error(
                f"[ApifyService] HTTP error starting Twitter actor: {e.response.status_code} - {e.response.text}"
            )
            raise Exception(f"Failed to start Twitter scraper: {e.response.status_code}")

        except Exception as e:
            logger.error(f"[ApifyService] Error starting Twitter actor: {str(e)}", exc_info=True)
            raise

    def _parse_twitter_results(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Parse raw Apify Twitter results into clean tweet objects.

        Args:
            results: Raw results from Apify

        Returns:
            List of cleaned tweet objects (original tweets only, no retweets/replies)
        """
        tweets = []

        total_items = len(results)
        filtered_retweets = 0
        filtered_replies = 0
        filtered_short = 0

        try:
            logger.info(f"[ApifyService] Parsing {total_items} Twitter result items from Apify")

            if results and len(results) > 0:
                first_item = results[0]
                logger.info(
                    f"[ApifyService] First Twitter result item structure: {list(first_item.keys())}",
                    extra={"sample_keys": list(first_item.keys()), "actor": self.twitter_actor_id}
                )

            for idx, item in enumerate(results):
                try:
                    # Skip retweets (should already be filtered by actor, but double-check)
                    is_retweet = (
                        item.get("isRetweet") or
                        item.get("retweeted_status") or
                        item.get("text", "").startswith("RT @")
                    )

                    if is_retweet:
                        filtered_retweets += 1
                        logger.debug(f"[ApifyService] Filtering out retweet {idx + 1}")
                        continue

                    # Skip replies
                    is_reply = (
                        item.get("isReply") or
                        item.get("in_reply_to_status_id") or
                        item.get("in_reply_to_user_id")
                    )

                    if is_reply:
                        filtered_replies += 1
                        logger.debug(f"[ApifyService] Filtering out reply {idx + 1}")
                        continue

                    # Extract tweet text
                    content = (
                        item.get("text") or
                        item.get("full_text") or
                        item.get("content") or
                        ""
                    ).strip()

                    # Filter out very short tweets (likely low quality)
                    if not content or len(content) < 50:
                        filtered_short += 1
                        logger.debug(f"[ApifyService] Skipping short/empty tweet {idx}: {len(content)} chars")
                        continue

                    # Parse date
                    created_at = item.get("created_at") or item.get("createdAt") or item.get("date")
                    posted_date = self._parse_date(created_at)

                    # Extract engagement metrics
                    engagement = {
                        "likes": item.get("favorite_count") or item.get("likes") or item.get("likeCount") or 0,
                        "retweets": item.get("retweet_count") or item.get("retweets") or item.get("retweetCount") or 0,
                        "replies": item.get("reply_count") or item.get("replies") or item.get("replyCount") or 0,
                        "views": item.get("view_count") or item.get("views") or item.get("viewCount") or 0
                    }

                    tweet = {
                        "content": content,
                        "posted_date": posted_date,
                        "engagement_metrics": engagement,
                        "platform": "twitter"
                    }

                    tweets.append(tweet)
                    logger.debug(f"[ApifyService] Successfully parsed tweet {idx + 1}: {content[:50]}...")

                except Exception as parse_error:
                    logger.warning(f"[ApifyService] Failed to parse Twitter item {idx}: {str(parse_error)}")
                    continue

            # Log filtering statistics
            total_filtered = filtered_retweets + filtered_replies + filtered_short
            filter_percentage = (total_filtered / total_items * 100) if total_items > 0 else 0

            logger.info(
                f"[ApifyService] ✅ Twitter parsing complete: {len(tweets)} original tweets kept from {total_items} items",
                extra={
                    "kept_tweets": len(tweets),
                    "total_items": total_items,
                    "total_filtered": total_filtered,
                    "filter_percentage": round(filter_percentage, 1),
                }
            )

            if total_filtered > 0:
                logger.info(
                    f"[ApifyService] 🔍 Twitter filtering breakdown ({total_filtered} filtered, {filter_percentage:.1f}%):\n"
                    f"  • Retweets: {filtered_retweets}\n"
                    f"  • Replies: {filtered_replies}\n"
                    f"  • Short/empty: {filtered_short}"
                )

            return tweets

        except Exception as e:
            logger.error(f"[ApifyService] Error parsing Twitter results: {str(e)}", exc_info=True)
            return tweets
