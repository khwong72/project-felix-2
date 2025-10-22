"""
Style Metrics Service - Statistical analysis of writing style.

Provides objective, quantifiable metrics for voice matching:
- Sentence structure patterns
- Lexical diversity
- Readability scores
- Punctuation patterns
"""
import re
from typing import List, Dict, Any
from statistics import mean, median, stdev
from app.core.logging import logger


class StyleMetricsService:
    """Service for calculating statistical writing style metrics."""

    @staticmethod
    def analyze_text(text: str) -> Dict[str, Any]:
        """
        Analyze a single text and return comprehensive style metrics.

        Args:
            text: The text to analyze

        Returns:
            Dict containing statistical metrics
        """
        sentences = StyleMetricsService._split_sentences(text)
        words = StyleMetricsService._extract_words(text)

        return {
            "sentence_metrics": StyleMetricsService._calculate_sentence_metrics(sentences),
            "word_metrics": StyleMetricsService._calculate_word_metrics(words),
            "lexical_metrics": StyleMetricsService._calculate_lexical_metrics(words),
            "punctuation_metrics": StyleMetricsService._calculate_punctuation_metrics(text),
            "readability": StyleMetricsService._calculate_readability(text, sentences, words),
        }

    @staticmethod
    def analyze_samples(sample_texts: List[str]) -> Dict[str, Any]:
        """
        Analyze multiple sample texts and aggregate metrics.

        Args:
            sample_texts: List of sample post texts

        Returns:
            Dict containing aggregated statistical metrics across all samples
        """
        if not sample_texts:
            return StyleMetricsService._get_default_metrics()

        # Analyze each sample
        all_metrics = [StyleMetricsService.analyze_text(text) for text in sample_texts]

        # Aggregate sentence metrics
        all_sentence_lengths = []
        all_question_counts = []
        all_exclamation_counts = []

        for m in all_metrics:
            all_sentence_lengths.extend(m["sentence_metrics"]["sentence_lengths"])
            all_question_counts.append(m["sentence_metrics"]["question_count"])
            all_exclamation_counts.append(m["sentence_metrics"]["exclamation_count"])

        # Aggregate word metrics
        all_word_lengths = []
        all_word_counts = []

        for m in all_metrics:
            all_word_lengths.extend(m["word_metrics"]["word_lengths"])
            all_word_counts.append(m["word_metrics"]["total_words"])

        # Aggregate lexical diversity
        all_lexical_diversity = [m["lexical_metrics"]["lexical_diversity"] for m in all_metrics]

        # Aggregate readability
        all_flesch_scores = [m["readability"]["flesch_reading_ease"] for m in all_metrics if m["readability"]["flesch_reading_ease"] is not None]

        return {
            "sentence_stats": {
                "avg_sentence_length": round(mean(all_sentence_lengths), 1) if all_sentence_lengths else 0,
                "median_sentence_length": round(median(all_sentence_lengths), 1) if all_sentence_lengths else 0,
                "sentence_length_stdev": round(stdev(all_sentence_lengths), 1) if len(all_sentence_lengths) > 1 else 0,
                "min_sentence_length": min(all_sentence_lengths) if all_sentence_lengths else 0,
                "max_sentence_length": max(all_sentence_lengths) if all_sentence_lengths else 0,
                "avg_questions_per_post": round(mean(all_question_counts), 1) if all_question_counts else 0,
                "avg_exclamations_per_post": round(mean(all_exclamation_counts), 1) if all_exclamation_counts else 0,
            },
            "word_stats": {
                "avg_words_per_post": round(mean(all_word_counts), 1) if all_word_counts else 0,
                "avg_word_length": round(mean(all_word_lengths), 1) if all_word_lengths else 0,
                "word_length_stdev": round(stdev(all_word_lengths), 1) if len(all_word_lengths) > 1 else 0,
            },
            "lexical_stats": {
                "avg_lexical_diversity": round(mean(all_lexical_diversity), 3) if all_lexical_diversity else 0,
            },
            "readability_stats": {
                "avg_flesch_score": round(mean(all_flesch_scores), 1) if all_flesch_scores else None,
            },
            "sample_count": len(sample_texts),
        }

    @staticmethod
    def compare_metrics(sample_metrics: Dict[str, Any], generated_metrics: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compare generated content metrics to sample metrics and calculate similarity scores.

        Args:
            sample_metrics: Aggregated metrics from sample posts
            generated_metrics: Metrics from generated content

        Returns:
            Dict containing comparison results and similarity scores
        """
        gen_sentence = generated_metrics["sentence_metrics"]
        gen_word = generated_metrics["word_metrics"]
        gen_lexical = generated_metrics["lexical_metrics"]

        sample_sentence = sample_metrics["sentence_stats"]
        sample_word = sample_metrics["word_stats"]
        sample_lexical = sample_metrics["lexical_stats"]

        # Calculate individual dimension similarities (0-1 scale)
        sentence_similarity = StyleMetricsService._calculate_similarity(
            gen_sentence["avg_sentence_length"],
            sample_sentence["avg_sentence_length"],
            tolerance=5.0  # Within 5 words is considered similar
        )

        word_length_similarity = StyleMetricsService._calculate_similarity(
            gen_word["avg_word_length"],
            sample_word["avg_word_length"],
            tolerance=0.5  # Within 0.5 characters
        )

        lexical_similarity = StyleMetricsService._calculate_similarity(
            gen_lexical["lexical_diversity"],
            sample_lexical["avg_lexical_diversity"],
            tolerance=0.1  # Within 0.1 diversity score
        )

        # Overall structural similarity (weighted average)
        overall_similarity = (
            sentence_similarity * 0.5 +
            word_length_similarity * 0.3 +
            lexical_similarity * 0.2
        )

        return {
            "overall_similarity": round(overall_similarity, 3),
            "dimension_similarities": {
                "sentence_structure": round(sentence_similarity, 3),
                "word_length": round(word_length_similarity, 3),
                "lexical_diversity": round(lexical_similarity, 3),
            },
            "differences": {
                "sentence_length_diff": round(gen_sentence["avg_sentence_length"] - sample_sentence["avg_sentence_length"], 1),
                "word_length_diff": round(gen_word["avg_word_length"] - sample_word["avg_word_length"], 2),
                "lexical_diversity_diff": round(gen_lexical["lexical_diversity"] - sample_lexical["avg_lexical_diversity"], 3),
            }
        }

    @staticmethod
    def _calculate_similarity(value1: float, value2: float, tolerance: float) -> float:
        """
        Calculate similarity between two values (0-1 scale).

        Args:
            value1: First value
            value2: Second value (reference)
            tolerance: Maximum difference for 100% similarity

        Returns:
            Similarity score from 0 (completely different) to 1 (identical)
        """
        if value2 == 0:
            return 1.0 if value1 == 0 else 0.0

        diff = abs(value1 - value2)

        if diff <= tolerance:
            # Linear decay within tolerance
            return 1.0 - (diff / tolerance)
        else:
            # Exponential decay beyond tolerance
            return max(0.0, 1.0 - (diff / (value2 + tolerance)))

    @staticmethod
    def _split_sentences(text: str) -> List[str]:
        """Split text into sentences."""
        # Simple sentence splitting (can be improved with NLP library)
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if s.strip()]

    @staticmethod
    def _extract_words(text: str) -> List[str]:
        """Extract words from text."""
        # Remove URLs, mentions, hashtags
        text = re.sub(r'http\S+|www\S+|@\S+|#\S+', '', text)
        # Extract words (alphanumeric sequences)
        words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
        return words

    @staticmethod
    def _calculate_sentence_metrics(sentences: List[str]) -> Dict[str, Any]:
        """Calculate sentence-level metrics."""
        sentence_lengths = [len(s.split()) for s in sentences if s]

        return {
            "sentence_count": len(sentences),
            "sentence_lengths": sentence_lengths,
            "avg_sentence_length": round(mean(sentence_lengths), 1) if sentence_lengths else 0,
            "median_sentence_length": round(median(sentence_lengths), 1) if sentence_lengths else 0,
            "sentence_length_variance": round(stdev(sentence_lengths), 1) if len(sentence_lengths) > 1 else 0,
            "question_count": sum(1 for s in sentences if '?' in s),
            "exclamation_count": sum(1 for s in sentences if '!' in s),
        }

    @staticmethod
    def _calculate_word_metrics(words: List[str]) -> Dict[str, Any]:
        """Calculate word-level metrics."""
        word_lengths = [len(w) for w in words]

        return {
            "total_words": len(words),
            "word_lengths": word_lengths,
            "avg_word_length": round(mean(word_lengths), 2) if word_lengths else 0,
            "median_word_length": round(median(word_lengths), 1) if word_lengths else 0,
        }

    @staticmethod
    def _calculate_lexical_metrics(words: List[str]) -> Dict[str, Any]:
        """Calculate lexical diversity and richness metrics."""
        if not words:
            return {"lexical_diversity": 0, "unique_words": 0}

        unique_words = set(words)
        lexical_diversity = len(unique_words) / len(words)

        return {
            "unique_words": len(unique_words),
            "lexical_diversity": round(lexical_diversity, 3),
        }

    @staticmethod
    def _calculate_punctuation_metrics(text: str) -> Dict[str, Any]:
        """Calculate punctuation usage patterns."""
        return {
            "comma_count": text.count(','),
            "semicolon_count": text.count(';'),
            "dash_count": text.count('-') + text.count('–') + text.count('—'),
            "colon_count": text.count(':'),
            "parentheses_count": text.count('(') + text.count(')'),
        }

    @staticmethod
    def _calculate_readability(text: str, sentences: List[str], words: List[str]) -> Dict[str, Any]:
        """
        Calculate readability scores.

        Flesch Reading Ease: 206.835 - 1.015(total words/total sentences) - 84.6(total syllables/total words)
        Score ranges:
        - 90-100: Very easy (5th grade)
        - 60-70: Standard (8th-9th grade)
        - 30-50: Difficult (college)
        - 0-30: Very difficult (college graduate)
        """
        if not sentences or not words:
            return {"flesch_reading_ease": None}

        total_sentences = len(sentences)
        total_words = len(words)

        if total_words == 0:
            return {"flesch_reading_ease": None}

        # Estimate syllables (simple approximation)
        total_syllables = sum(StyleMetricsService._count_syllables(word) for word in words)

        # Flesch Reading Ease
        flesch = 206.835 - 1.015 * (total_words / total_sentences) - 84.6 * (total_syllables / total_words)

        return {
            "flesch_reading_ease": round(flesch, 1),
        }

    @staticmethod
    def _count_syllables(word: str) -> int:
        """
        Estimate syllable count for a word.
        Simple heuristic: count vowel groups.
        """
        word = word.lower()
        syllables = 0
        previous_was_vowel = False

        for char in word:
            is_vowel = char in 'aeiouy'
            if is_vowel and not previous_was_vowel:
                syllables += 1
            previous_was_vowel = is_vowel

        # Adjust for silent 'e'
        if word.endswith('e'):
            syllables -= 1

        # Every word has at least one syllable
        return max(1, syllables)

    @staticmethod
    def _get_default_metrics() -> Dict[str, Any]:
        """Return default metrics when no samples available."""
        return {
            "sentence_stats": {
                "avg_sentence_length": 15,
                "median_sentence_length": 15,
                "sentence_length_stdev": 0,
                "min_sentence_length": 0,
                "max_sentence_length": 0,
                "avg_questions_per_post": 0,
                "avg_exclamations_per_post": 0,
            },
            "word_stats": {
                "avg_words_per_post": 100,
                "avg_word_length": 5,
                "word_length_stdev": 0,
            },
            "lexical_stats": {
                "avg_lexical_diversity": 0.5,
            },
            "readability_stats": {
                "avg_flesch_score": None,
            },
            "sample_count": 0,
        }
