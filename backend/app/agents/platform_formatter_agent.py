"""
Platform Formatter Agent - Optimizes content for specific platforms.

Adapts formatting, structure, and stylistic elements while maintaining the executive's voice.
"""
from typing import Dict, Any
from app.agents.base_agent import BaseAgent
from app.core.logging import logger


class PlatformFormatterAgent(BaseAgent):
    """
    Agent responsible for platform-specific content formatting.
    Maintains the executive's voice while optimizing format for each platform.
    """

    # Platform-specific formatting rules
    PLATFORM_RULES = {
        "linkedin": {
            "max_length": 3000,
            "optimal_length": "2-3 paragraphs (150-300 words)",
            "line_breaks": "Use generous line breaks between paragraphs",
            "hashtags": "2-5 relevant hashtags at the end",
            "emojis": "Professional use only (1-2 per post, if appropriate)",
            "tone": "Professional yet conversational",
            "formatting": "Bold key points with **text**, use bullet points sparingly",
            "call_to_action": "Subtle - ask a question or invite discussion"
        },
        "twitter": {
            "max_length": 280,
            "optimal_length": "200-280 characters for single tweet, thread if needed",
            "line_breaks": "Minimal, each tweet should be punchy",
            "hashtags": "1-3 trending or relevant hashtags",
            "emojis": "Strategic use for engagement (2-3 per tweet)",
            "tone": "Punchy, direct, opinionated",
            "formatting": "Short sentences, one idea per tweet in threads",
            "call_to_action": "Strong - ask for RT, reply, or direct action"
        }
    }

    def __init__(self):
        super().__init__(name="PlatformFormatterAgent")

    def format(
        self,
        content: str,
        platform: str,
        voice_profile: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Format content for a specific platform while maintaining voice.

        Args:
            content: The generated content to format
            platform: Target platform (linkedin, twitter)
            voice_profile: Executive's voice profile metadata

        Returns:
            Dict containing formatted content and metadata
        """
        logger.info(
            f"[PlatformFormatterAgent] Formatting content for {platform}",
            extra={"platform": platform, "content_length": len(content)}
        )

        # Get platform rules
        rules = self.PLATFORM_RULES.get(platform.lower(), self.PLATFORM_RULES["linkedin"])

        # Build formatting prompt
        system_prompt = self._build_system_prompt(platform, rules, voice_profile)
        user_message = self._build_user_message(content, platform, rules)

        try:
            response = self.call_claude(
                system_prompt=system_prompt,
                user_message=user_message,
                temperature=0.7,
                max_tokens=2000
            )

            formatted_content = response["content"].strip()

            # Validate length for platform
            validation_result = self._validate_format(formatted_content, platform, rules)

            logger.info(
                f"[PlatformFormatterAgent] Formatting complete",
                extra={
                    "platform": platform,
                    "original_length": len(content),
                    "formatted_length": len(formatted_content),
                    "valid": validation_result["valid"]
                }
            )

            return {
                "formatted_content": formatted_content,
                "platform": platform,
                "valid": validation_result["valid"],
                "warnings": validation_result.get("warnings", []),
                "usage": response["usage"]
            }

        except Exception as e:
            logger.error(
                f"[PlatformFormatterAgent] Formatting failed: {str(e)}",
                exc_info=True
            )
            # Return original content if formatting fails
            return {
                "formatted_content": content,
                "platform": platform,
                "valid": False,
                "warnings": [f"Formatting failed: {str(e)}"],
                "usage": {"input_tokens": 0, "output_tokens": 0}
            }

    def _build_system_prompt(
        self,
        platform: str,
        rules: Dict[str, str],
        voice_profile: Dict[str, Any]
    ) -> str:
        """Build system prompt for platform formatting."""

        # Extract voice characteristics
        tone = voice_profile.get("tone", {})
        formality = tone.get("formality", 7)
        sentence_structure = voice_profile.get("sentence_structure", {})
        formatting_prefs = voice_profile.get("formatting", {})

        return f"""You are a platform optimization expert specializing in {platform} content.

Your task: Reformat the provided content to maximize engagement on {platform} while MAINTAINING the executive's authentic voice.

PLATFORM RULES FOR {platform.upper()}:
- Optimal length: {rules['optimal_length']}
- Max length: {rules['max_length']} characters
- Line breaks: {rules['line_breaks']}
- Hashtags: {rules['hashtags']}
- Emojis: {rules['emojis']}
- Tone: {rules['tone']}
- Formatting: {rules['formatting']}
- Call-to-action: {rules['call_to_action']}

EXECUTIVE'S VOICE TO MAINTAIN:
- Formality level: {formality}/10
- Sentence variety: {sentence_structure.get('variety', 'mixed')}
- Emoji usage: {'yes' if formatting_prefs.get('uses_emojis', False) else 'minimal/none'}
- Hashtag style: {formatting_prefs.get('hashtag_style', 'end of post')}

CRITICAL RULES:
1. DO NOT change the core message or meaning
2. DO NOT alter the executive's unique phrases or vocabulary
3. ONLY adjust formatting, structure, and platform-specific elements
4. Maintain the same level of formality and personality
5. Keep all factual claims intact
6. If Twitter: create a thread if content exceeds 280 chars (number each tweet)
7. Return ONLY the formatted content, no explanations or meta-commentary

PRESERVE AUTHENTICITY: The content should sound EXACTLY like the executive, just optimized for {platform}."""

    def _build_user_message(
        self,
        content: str,
        platform: str,
        rules: Dict[str, str]
    ) -> str:
        """Build user message with formatting instructions."""

        return f"""Format this content for {platform}:

{content}

Remember:
- Max length: {rules['max_length']} chars
- {rules['optimal_length']}
- {rules['hashtags']}
- Maintain the executive's authentic voice

Return the formatted content only."""

    def _validate_format(
        self,
        content: str,
        platform: str,
        rules: Dict[str, str]
    ) -> Dict[str, Any]:
        """Validate formatted content meets platform requirements."""

        warnings = []
        max_length = rules["max_length"]

        # Check length
        if len(content) > max_length:
            warnings.append(
                f"Content exceeds {platform} max length ({len(content)} > {max_length} chars)"
            )

        # Platform-specific validations
        if platform == "twitter":
            # Check if it's a thread
            if "1/" in content or "1." in content:
                # It's a thread, that's fine
                tweets = content.split("\n\n")
                for i, tweet in enumerate(tweets):
                    if len(tweet) > 280:
                        warnings.append(
                            f"Tweet {i+1} in thread exceeds 280 chars ({len(tweet)} chars)"
                        )

        elif platform == "linkedin":
            # Check for reasonable paragraph structure
            if "\n\n" not in content and len(content) > 500:
                warnings.append("Long LinkedIn post should have paragraph breaks")

        valid = len(warnings) == 0

        return {
            "valid": valid,
            "warnings": warnings
        }
