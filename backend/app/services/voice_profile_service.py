"""
Voice Profile Service - Manages voice profile generation and caching.
"""
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
from app.agents.voice_analysis_agent import VoiceAnalysisAgent
from app.core.supabase import get_supabase
from app.core.logging import logger


class VoiceProfileService:
    """
    Service for generating, storing, and retrieving executive voice profiles.
    """

    def __init__(self):
        self.voice_agent = VoiceAnalysisAgent()

    async def get_or_generate_profile(
        self,
        executive_id: int,
        sample_posts: List[str],
        executive_name: str = "the executive",
        platform: Optional[str] = None,
        force_regenerate: bool = False,
    ) -> Dict[str, Any]:
        """
        Get cached voice profile or generate a new one.

        Args:
            executive_id: ID of the executive
            sample_posts: List of sample post content strings
            executive_name: Name of the executive for context
            platform: Optional platform to generate platform-specific profile (linkedin, twitter)
            force_regenerate: Force regeneration even if cached profile exists

        Returns:
            Dict containing voice profile and metadata
        """
        logger.info(
            f"[VoiceProfileService] Getting voice profile for executive",
            extra={
                "executive_id": executive_id,
                "platform": platform or "all",
                "force_regenerate": force_regenerate,
                "sample_count": len(sample_posts),
            },
        )

        # Check if we should regenerate
        should_regenerate = force_regenerate or not await self._has_valid_cache(
            executive_id, len(sample_posts), platform
        )

        if should_regenerate:
            # Generate new profile
            logger.info(
                f"[VoiceProfileService] Generating new voice profile",
                extra={"executive_id": executive_id, "platform": platform or "all"},
            )
            profile_data = self.voice_agent.analyze_voice(sample_posts, executive_name)

            # Store in database (with platform key if specified)
            await self._store_profile(executive_id, profile_data, platform)

            return profile_data
        else:
            # Return cached profile
            logger.info(
                f"[VoiceProfileService] Using cached voice profile",
                extra={"executive_id": executive_id, "platform": platform or "all"},
            )
            return await self._get_cached_profile(executive_id, platform)

    async def _has_valid_cache(
        self,
        executive_id: int,
        current_sample_count: int,
        platform: Optional[str] = None
    ) -> bool:
        """
        Check if executive has a valid cached voice profile.

        Profile is valid if:
        1. voice_metadata exists and is not null
        2. Profile was generated from similar number of samples (within 1)
        3. If platform specified, platform-specific profile exists
        4. Profile is not too old (< 30 days) - optional for now

        Args:
            executive_id: ID of the executive
            current_sample_count: Current number of sample posts available
            platform: Optional platform key to check (linkedin, twitter)

        Returns:
            True if valid cache exists
        """
        try:
            supabase = get_supabase()

            result = supabase.table("executives")\
                .select("voice_metadata, updated_at")\
                .eq("id", executive_id)\
                .single()\
                .execute()

            if not result.data or not result.data.get("voice_metadata"):
                logger.info(
                    "[VoiceProfileService] No cached profile found",
                    extra={"executive_id": executive_id},
                )
                return False

            voice_metadata = result.data["voice_metadata"]

            # If platform-specific profile requested, check if it exists
            if platform:
                platform_key = f"{platform}_profile"
                if platform_key not in voice_metadata:
                    logger.info(
                        f"[VoiceProfileService] No cached {platform} profile found",
                        extra={"executive_id": executive_id, "platform": platform},
                    )
                    return False
                # Check the platform-specific profile
                profile_to_check = voice_metadata[platform_key]
            else:
                # Check the general profile (backward compatibility)
                profile_to_check = voice_metadata

            # Check if sample count is similar
            cached_sample_count = profile_to_check.get("sample_count", 0)
            if abs(cached_sample_count - current_sample_count) > 1:
                logger.info(
                    "[VoiceProfileService] Sample count changed significantly",
                    extra={
                        "executive_id": executive_id,
                        "platform": platform or "all",
                        "cached_count": cached_sample_count,
                        "current_count": current_sample_count,
                    },
                )
                return False

            logger.info(
                "[VoiceProfileService] Valid cached profile exists",
                extra={
                    "executive_id": executive_id,
                    "platform": platform or "all",
                    "sample_count": cached_sample_count,
                },
            )
            return True

        except Exception as e:
            logger.error(
                f"[VoiceProfileService] Error checking cache: {str(e)}",
                exc_info=True,
            )
            return False

    async def _get_cached_profile(
        self,
        executive_id: int,
        platform: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Retrieve cached voice profile from database.

        Args:
            executive_id: ID of the executive
            platform: Optional platform to retrieve platform-specific profile

        Returns:
            Dict containing cached voice profile
        """
        try:
            supabase = get_supabase()

            result = supabase.table("executives")\
                .select("voice_metadata")\
                .eq("id", executive_id)\
                .single()\
                .execute()

            if result.data and result.data.get("voice_metadata"):
                voice_metadata = result.data["voice_metadata"]

                # If platform specified, return platform-specific profile
                if platform:
                    platform_key = f"{platform}_profile"
                    if platform_key in voice_metadata:
                        return voice_metadata[platform_key]
                    else:
                        # Fallback to general profile if platform-specific not found
                        logger.warning(
                            f"[VoiceProfileService] Platform-specific profile not found, using general profile",
                            extra={"executive_id": executive_id, "platform": platform}
                        )
                        return voice_metadata

                # Return general profile
                return voice_metadata

            # Return default if not found
            return self.voice_agent._get_default_profile()

        except Exception as e:
            logger.error(
                f"[VoiceProfileService] Error retrieving cached profile: {str(e)}",
                exc_info=True,
            )
            return self.voice_agent._get_default_profile()

    async def _store_profile(
        self,
        executive_id: int,
        profile_data: Dict[str, Any],
        platform: Optional[str] = None
    ) -> bool:
        """
        Store voice profile in database.

        Args:
            executive_id: ID of the executive
            profile_data: Voice profile data to store
            platform: Optional platform to store as platform-specific profile

        Returns:
            True if successful
        """
        try:
            supabase = get_supabase()

            # Add timestamp to profile data
            profile_data_with_meta = {
                **profile_data,
                "generated_at": datetime.utcnow().isoformat(),
            }

            # If platform specified, store as platform-specific profile
            if platform:
                # Get existing voice_metadata to merge
                existing_result = supabase.table("executives")\
                    .select("voice_metadata")\
                    .eq("id", executive_id)\
                    .single()\
                    .execute()

                existing_metadata = existing_result.data.get("voice_metadata", {}) if existing_result.data else {}

                # Store under platform key
                platform_key = f"{platform}_profile"
                updated_metadata = {
                    **existing_metadata,
                    platform_key: profile_data_with_meta
                }

                result = supabase.table("executives")\
                    .update({"voice_metadata": updated_metadata})\
                    .eq("id", executive_id)\
                    .execute()
            else:
                # Store as general profile (backward compatibility)
                result = supabase.table("executives")\
                    .update({"voice_metadata": profile_data_with_meta})\
                    .eq("id", executive_id)\
                    .execute()

            logger.info(
                "[VoiceProfileService] Voice profile stored successfully",
                extra={"executive_id": executive_id, "platform": platform or "all"},
            )
            return True

        except Exception as e:
            # Silently fail if voice_metadata field is incompatible
            logger.debug(
                f"[VoiceProfileService] Error storing profile (non-critical): {str(e)}",
                exc_info=True,
            )
            return False

    async def regenerate_profile(self, executive_id: int) -> Dict[str, Any]:
        """
        Force regeneration of voice profile for an executive.

        Args:
            executive_id: ID of the executive

        Returns:
            Dict containing new voice profile
        """
        logger.info(
            f"[VoiceProfileService] Force regenerating voice profile",
            extra={"executive_id": executive_id},
        )

        try:
            # Get executive details
            supabase = get_supabase()

            exec_result = supabase.table("executives")\
                .select("name")\
                .eq("id", executive_id)\
                .single()\
                .execute()

            executive_name = exec_result.data.get("name", "the executive") if exec_result.data else "the executive"

            # Get sample posts
            posts_result = supabase.table("executive_posts")\
                .select("content")\
                .eq("executive_id", executive_id)\
                .order("posted_date", desc=True)\
                .limit(5)\
                .execute()

            sample_posts = [post["content"] for post in posts_result.data if post.get("content")] if posts_result.data else []

            if not sample_posts:
                logger.warning(
                    "[VoiceProfileService] No sample posts found for profile regeneration",
                    extra={"executive_id": executive_id},
                )
                return self.voice_agent._get_default_profile()

            # Generate new profile
            return await self.get_or_generate_profile(
                executive_id=executive_id,
                sample_posts=sample_posts,
                executive_name=executive_name,
                force_regenerate=True,
            )

        except Exception as e:
            logger.error(
                f"[VoiceProfileService] Error regenerating profile: {str(e)}",
                exc_info=True,
            )
            return self.voice_agent._get_default_profile()

    async def get_sample_posts_by_platform(
        self,
        executive_id: int,
        platform: Optional[str] = None,
        limit: int = 15
    ) -> List[str]:
        """
        Get sample posts for an executive, optionally filtered by platform.

        Args:
            executive_id: ID of the executive
            platform: Optional platform filter (linkedin, twitter)
            limit: Maximum number of posts to retrieve

        Returns:
            List of post content strings
        """
        try:
            supabase = get_supabase()

            query = supabase.table("executive_posts")\
                .select("content")\
                .eq("executive_id", executive_id)\
                .order("posted_date", desc=True)\
                .limit(limit)

            # Apply platform filter if specified
            if platform:
                query = query.eq("platform", platform)

            result = query.execute()

            sample_posts = [
                post["content"]
                for post in result.data
                if post.get("content")
            ] if result.data else []

            logger.info(
                f"[VoiceProfileService] Retrieved {len(sample_posts)} sample posts",
                extra={
                    "executive_id": executive_id,
                    "platform": platform or "all",
                    "count": len(sample_posts)
                }
            )

            return sample_posts

        except Exception as e:
            logger.error(
                f"[VoiceProfileService] Error retrieving sample posts: {str(e)}",
                exc_info=True
            )
            return []
