"""
Quality Service - Calculate objective quality metrics for content.
No API calls, pure Python logic.
"""
import re
import statistics
from typing import Dict, Any
from app.core.logging import logger


MIN_BURSTINESS = 8.0
WORD_COUNT_MIN = 200
WORD_COUNT_MAX = 300


class QualityService:
    """
    Service for calculating content quality metrics locally (no API calls).
    """

    @staticmethod
    def calculate_metrics(content: str) -> Dict[str, Any]:
        """
        Calculate all quality metrics for content.

        Args:
            content: The content to analyze

        Returns:
            Dict containing all quality metrics
        """
        logger.info("[QualityService] Calculating quality metrics")

        # Word count
        words = content.split()
        word_count = len(words)

        # Sentence count and lengths
        sentences = re.split(r'[.!?]+', content)
        sentences = [s.strip() for s in sentences if s.strip()]
        sentence_count = len(sentences)

        # Sentence length distribution
        sentence_lengths = [len(s.split()) for s in sentences]

        # Burstiness (standard deviation of sentence lengths)
        burstiness = 0.0
        if len(sentence_lengths) >= 2:
            try:
                burstiness = statistics.stdev(sentence_lengths)
            except statistics.StatisticsError:
                burstiness = 0.0

        # Average sentence length
        avg_sentence_length = word_count / sentence_count if sentence_count > 0 else 0

        # Quality score components
        score_components = {}

        # Word count score (0-0.25)
        if WORD_COUNT_MIN <= word_count <= WORD_COUNT_MAX:
            score_components["word_count"] = 0.25
        elif word_count < WORD_COUNT_MIN:
            # Penalty for being too short
            ratio = word_count / WORD_COUNT_MIN
            score_components["word_count"] = 0.25 * ratio
        else:
            # Penalty for being too long
            excess = word_count - WORD_COUNT_MAX
            penalty = min(excess / 100, 0.25)  # Max penalty of 0.25
            score_components["word_count"] = max(0, 0.25 - penalty)

        # Burstiness score (0-0.25)
        if burstiness >= MIN_BURSTINESS:
            score_components["burstiness"] = 0.25
        else:
            # Partial credit if close
            ratio = burstiness / MIN_BURSTINESS
            score_components["burstiness"] = 0.25 * ratio

        # Sentence count score (0-0.15)
        # Ideal: 8-15 sentences for this length
        if 8 <= sentence_count <= 15:
            score_components["sentence_count"] = 0.15
        elif sentence_count < 8:
            score_components["sentence_count"] = 0.15 * (sentence_count / 8)
        else:
            score_components["sentence_count"] = 0.15 * (15 / sentence_count)

        # Calculate total quality score
        quality_score = sum(score_components.values())

        metrics = {
            "word_count": word_count,
            "sentence_count": sentence_count,
            "avg_sentence_length": round(avg_sentence_length, 1),
            "burstiness_score": round(burstiness, 2),
            "quality_score": round(quality_score, 3),
            "score_components": {
                k: round(v, 3) for k, v in score_components.items()
            },
            "meets_word_count": WORD_COUNT_MIN <= word_count <= WORD_COUNT_MAX,
            "meets_burstiness": burstiness >= MIN_BURSTINESS,
        }

        logger.info(
            "[QualityService] Metrics calculated",
            extra={
                "word_count": word_count,
                "burstiness": round(burstiness, 2),
                "quality_score": round(quality_score, 3),
            },
        )

        return metrics

    @staticmethod
    def extract_hook(content: str) -> str:
        """
        Extract the first sentence as a hook.

        Args:
            content: The full content

        Returns:
            First sentence (hook)
        """
        sentences = re.split(r'[.!?]+', content)
        sentences = [s.strip() for s in sentences if s.strip()]

        if sentences:
            return sentences[0]
        return ""
