"""
Style Agent - Validates content style and authenticity.
"""
import re
from typing import Dict, List, Any

from app.agents.base_agent import BaseAgent
from app.agents.constants import (
    FORBIDDEN_WORDS, FORBIDDEN_CHARS, WORD_COUNT_MIN, WORD_COUNT_MAX
)
from app.core.logging import logger

MIN_BURSTINESS = 8.0


class StyleAgent(BaseAgent):
    """
    Agent responsible for validating style and authenticity of content.
    """

    def __init__(self):
        super().__init__(name="StyleAgent")

    def validate(self, content: str) -> Dict[str, Any]:
        """
        Validate content style and return issues.

        Args:
            content: The generated content to validate

        Returns:
            Dict containing validation results and issues
        """
        logger.info(f"[StyleAgent] Validating content style")

        issues = []

        # Check for forbidden characters
        char_issues = self._check_forbidden_chars(content)
        issues.extend(char_issues)

        # Check for forbidden words (AI markers)
        word_issues = self._check_forbidden_words(content)
        issues.extend(word_issues)

        # Check word count
        word_count_issues = self._check_word_count(content)
        issues.extend(word_count_issues)

        # Check sentence variety (burstiness)
        burstiness_issues = self._check_burstiness(content)
        issues.extend(burstiness_issues)

        # Use Claude for deeper style analysis if no obvious issues
        if len(issues) == 0:
            ai_detection_issues = self._check_ai_detection(content)
            issues.extend(ai_detection_issues)

        passed = len(issues) == 0

        logger.info(
            f"[StyleAgent] Validation complete",
            extra={"passed": passed, "issues_count": len(issues)},
        )

        return {
            "passed": passed,
            "issues": issues,
            "usage": self.get_token_usage() if not passed else {"input_tokens": 0, "output_tokens": 0},
        }

    def _check_forbidden_chars(self, content: str) -> List[str]:
        """Check for forbidden characters like M-dash."""
        issues = []
        for char in FORBIDDEN_CHARS:
            if char in content:
                count = content.count(char)
                issues.append(
                    f"Contains {count} forbidden character(s): '{char}' (use regular hyphen instead)"
                )
        return issues

    def _check_forbidden_words(self, content: str) -> List[str]:
        """Check for AI marker words."""
        issues = []
        content_lower = content.lower()

        found_words = []
        for word in FORBIDDEN_WORDS:
            # Use word boundaries to avoid false positives
            pattern = r'\b' + re.escape(word) + r'\b'
            if re.search(pattern, content_lower):
                found_words.append(word)

        if found_words:
            issues.append(
                f"Contains AI marker word(s): {', '.join(found_words)} - sounds too artificial"
            )

        return issues

    def _check_word_count(self, content: str) -> List[str]:
        """Check if word count is within acceptable range."""
        issues = []
        words = content.split()
        word_count = len(words)

        if word_count < WORD_COUNT_MIN:
            issues.append(
                f"Too short: {word_count} words (minimum {WORD_COUNT_MIN})"
            )
        elif word_count > WORD_COUNT_MAX:
            issues.append(
                f"Too long: {word_count} words (maximum {WORD_COUNT_MAX})"
            )

        return issues

    def _check_burstiness(self, content: str) -> List[str]:
        """Calculate burstiness (sentence length variation)."""
        issues = []

        # Split into sentences
        sentences = re.split(r'[.!?]+', content)
        sentences = [s.strip() for s in sentences if s.strip()]

        if len(sentences) < 3:
            issues.append("Too few sentences for proper flow")
            return issues

        # Calculate word count per sentence
        sentence_lengths = [len(s.split()) for s in sentences]

        # Calculate standard deviation (burstiness)
        import statistics
        try:
            burstiness = statistics.stdev(sentence_lengths)

            if burstiness < MIN_BURSTINESS:
                issues.append(
                    f"Low sentence variety (burstiness: {burstiness:.1f}, need >{MIN_BURSTINESS}) - vary sentence length more"
                )
        except statistics.StatisticsError:
            # Not enough data
            pass

        return issues

    def _check_ai_detection(self, content: str) -> List[str]:
        """Use Claude to detect if content sounds too AI-generated."""
        issues = []

        system_prompt = """You are an AI detection expert. Analyze the following LinkedIn post and determine if it sounds authentically human or artificially generated.

Look for signs of AI writing:
- Overly formal or corporate language
- Lack of personal voice or opinion
- Generic platitudes
- Too perfect grammar/structure
- Lack of specific examples or stories
- Monotonous rhythm

Respond with ONLY ONE of these:
- PASS (if it sounds authentically human)
- FAIL: [brief reason why it sounds artificial]
"""

        user_message = f"Analyze this LinkedIn post:\n\n{content}"

        try:
            response = self.call_claude(
                system_prompt=system_prompt,
                user_message=user_message,
                temperature=0.3,
                max_tokens=200,
            )

            result = response["content"].strip()

            if not result.startswith("PASS"):
                # Extract reason if available
                if ":" in result:
                    reason = result.split(":", 1)[1].strip()
                else:
                    reason = "sounds too AI-generated"
                issues.append(f"AI detection: {reason}")

        except Exception as e:
            logger.warning(f"[StyleAgent] AI detection check failed: {str(e)}")
            # Don't add an issue if the check itself fails

        return issues
