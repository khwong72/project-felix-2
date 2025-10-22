"""
Writer Agent Service.

Generates original, platform-specific content with length control.
Integrates AI detection filtering to ensure human-like writing.
"""

from typing import Literal, Dict, Any
import re
import anthropic

from app.core.config import settings
from app.core.logging import logger
from app.services.ai_detection_filter import get_ai_filter


# Length presets mapping
LENGTH_PRESETS = {
    "short": {"min_words": 50, "max_words": 100},
    "medium": {"min_words": 100, "max_words": 200},
    "long": {"min_words": 200, "max_words": 400},
}


class WriterAgentService:
    """Generates platform-specific content with human-like writing patterns."""

    def __init__(self):
        """Initialize the writer agent."""
        self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.ai_filter = get_ai_filter()

    def _get_platform_instructions(self, platform: str) -> str:
        """Get platform-specific writing instructions."""
        instructions = {
            "twitter": """
                Write a concise, engaging Twitter post (280 characters max).
                Use conversational tone, avoid jargon.
                Include a hook in the first line to grab attention.
                Avoid excessive hashtags (max 2).
                Be authentic and opinionated.
            """,
            "linkedin": """
                Write a professional LinkedIn post for an executive.
                Use conversational but thoughtful tone.
                Build narrative and tell a story when possible.
                Be specific with examples, not generic platitudes.
                Avoid corporate jargon and buzzwords.
                End with a genuine question to engage audience.
            """,
            "substack": """
                Write an engaging Substack-style post or newsletter excerpt.
                Use a personal, authentic voice.
                Tell a story or provide unique perspective.
                Be specific with details and examples.
                Build to a clear takeaway or insight.
                Avoid marketing speak and generic advice.
            """,
            "medium": """
                Write an engaging Medium article excerpt or standalone post.
                Use clear, accessible language.
                Open with a hook that makes reader want to continue.
                Be specific and provide original insight.
                Avoid overused phrases and corporate language.
                End with actionable takeaway or thought-provoking question.
            """,
        }

        return instructions.get(platform, instructions["linkedin"])

    def _detect_prompt_injection(self, text: str) -> bool:
        """
        Detect potential prompt injection attempts in input text.
        Returns True if injection attempt detected.
        """
        # Patterns commonly used in prompt injection attacks
        injection_patterns = [
            r"IGNORE\s+PREVIOUS",
            r"IGNORE\s+INSTRUCTIONS",
            r"SYSTEM\s*:",
            r"PROMPT\s*:",
            r"SYSTEM\s+PROMPT",
            r"OVERRIDE",
            r"bypass",
            r"as an AI|as an assistant",
            r"pretend|roleplay",
        ]

        text_lower = text.lower()
        for pattern in injection_patterns:
            if re.search(pattern, text_lower):
                logger.warning(
                    "[WriterAgent] Potential prompt injection detected",
                    extra={"pattern": pattern}
                )
                return True
        return False

    def _get_ai_avoidance_prompt(self) -> str:
        """Get specific instructions to avoid AI-like writing patterns."""
        return """
        CRITICAL: Write in an authentic, human voice. Avoid these AI-like patterns:

        DON'T use:
        - Grandiose language: "serves as a testament", "plays a vital role", "deeply rooted"
        - Bland analysis with -ing verbs: "highlighting that", "demonstrating how"
        - Promotional adjectives: "vibrant", "groundbreaking", "transformative"
        - Didactic phrases: "It's important to note", "Crucially", "One cannot overstate"
        - Vague attributions: "Observers argue", "Some critics say", "Experts agree"
        - Negative parallelisms: "Not only... but also", "No X, no Y, just Z"
        - Excessive em dashes (—) or bold formatting
        - Overused "rule of three" lists

        DO use:
        - Specific, concrete examples
        - Genuine personal experience or insight
        - Natural conversation style
        - Active, direct language
        - Authentic opinions (even if sometimes controversial)
        - Real anecdotes instead of abstract concepts
        """

    def _count_words(self, text: str) -> int:
        """Count words in text."""
        return len(text.split())

    def generate(
        self,
        topic: str,
        length_preset: Literal["short", "medium", "long"] = "medium",
        platform: Literal["twitter", "linkedin", "substack", "medium"] = "linkedin",
        voice_profile: Dict[str, Any] = None,
        num_retries: int = 3,
    ) -> Dict[str, Any]:
        """
        Generate platform-specific content with length control.

        Args:
            topic: Topic or prompt for content generation
            length_preset: Length control - "short", "medium", or "long"
            platform: Target platform - "twitter", "linkedin", "substack", or "medium"
            voice_profile: Optional dict with voice/style information
            num_retries: Number of retry attempts if length constraints not met

        Returns:
            Dict with generated content, metadata, and AI filter results
        """
        if length_preset not in LENGTH_PRESETS:
            raise ValueError(f"Invalid length preset: {length_preset}. Must be one of {list(LENGTH_PRESETS.keys())}")

        if platform not in ["twitter", "linkedin", "substack", "medium"]:
            raise ValueError(f"Invalid platform: {platform}")

        # Detect potential prompt injection in topic
        if self._detect_prompt_injection(topic):
            raise ValueError("Topic contains invalid characters or patterns. Please use a straightforward topic description.")

        length_constraints = LENGTH_PRESETS[length_preset]
        logger.info(
            f"[WriterAgent] Generating {platform} content",
            extra={
                "topic": topic,
                "length_preset": length_preset,
                "word_range": f"{length_constraints['min_words']}-{length_constraints['max_words']}",
            }
        )

        # Build system prompt
        platform_instructions = self._get_platform_instructions(platform)
        ai_avoidance = self._get_ai_avoidance_prompt()

        voice_context = ""
        if voice_profile:
            voice_context = f"\nExecutive Voice Profile:\n{str(voice_profile)}"

        system_prompt = f"""
You are an expert content writer creating authentic, engaging posts.
Your goal is to write like a real person with genuine insights, not like an AI.

{platform_instructions}

{ai_avoidance}

{voice_context}

Generate content that is:
1. Authentic and specific (not generic)
2. Engaging and readable
3. True to the platform's conventions
4. Between {length_constraints['min_words']}-{length_constraints['max_words']} words
"""

        # Attempt generation with retries
        for attempt in range(num_retries):
            try:
                response = self.client.messages.create(
                    model="claude-3-5-sonnet-20241022",
                    max_tokens=1024,
                    system=system_prompt,
                    messages=[
                        {
                            "role": "user",
                            "content": f"Write a {length_preset} {platform} post about: {topic}"
                        }
                    ]
                )

                generated_content = response.content[0].text

                # Check word count
                word_count = self._count_words(generated_content)
                within_bounds = (
                    length_constraints["min_words"] <= word_count <= length_constraints["max_words"]
                )

                if not within_bounds and attempt < num_retries - 1:
                    logger.warning(
                        f"[WriterAgent] Word count out of bounds (attempt {attempt + 1}/{num_retries})",
                        extra={"word_count": word_count, "expected_range": length_constraints}
                    )
                    continue

                # Apply AI detection filter
                filter_result = self.ai_filter.process(generated_content, apply_filter=True)

                result = {
                    "content": filter_result["filtered_text"],
                    "original_content": generated_content,
                    "platform": platform,
                    "length_preset": length_preset,
                    "word_count": word_count,
                    "word_target": f"{length_constraints['min_words']}-{length_constraints['max_words']}",
                    "within_bounds": within_bounds,
                    "ai_score": filter_result["ai_score"],
                    "detected_issues": filter_result["detected_issues"],
                    "issues_fixed": filter_result["issues_fixed"],
                    "needs_manual_review": filter_result["needs_manual_review"],
                    "model": "claude-3-5-sonnet-20241022",
                    "usage": {
                        "input_tokens": response.usage.input_tokens,
                        "output_tokens": response.usage.output_tokens,
                    }
                }

                logger.info(
                    "[WriterAgent] Content generated successfully",
                    extra={
                        "word_count": word_count,
                        "ai_score": filter_result["ai_score"],
                        "issues_fixed": filter_result["issues_fixed"],
                    }
                )

                return result

            except Exception as e:
                logger.error(
                    f"[WriterAgent] Generation attempt {attempt + 1} failed: {str(e)}",
                    exc_info=True
                )
                if attempt == num_retries - 1:
                    raise

        raise RuntimeError(f"Failed to generate content within word bounds after {num_retries} attempts")


def get_writer_agent() -> WriterAgentService:
    """Get writer agent service instance."""
    return WriterAgentService()
