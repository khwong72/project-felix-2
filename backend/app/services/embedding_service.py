"""
Embedding Service - Semantic similarity analysis using TF-IDF embeddings.

Provides lightweight semantic similarity scoring for voice matching.
For MVP: Uses TF-IDF vectors with cosine similarity.
Future: Can upgrade to sentence-transformers or Claude embeddings.
"""
import re
from typing import List, Dict, Any
from collections import Counter
import math
from app.core.logging import logger


class EmbeddingService:
    """Service for calculating semantic similarity between texts."""

    @staticmethod
    def calculate_similarity(text1: str, text2: str) -> float:
        """
        Calculate semantic similarity between two texts using TF-IDF cosine similarity.

        Args:
            text1: First text
            text2: Second text

        Returns:
            Similarity score from 0 (completely different) to 1 (identical)
        """
        # Preprocess texts
        tokens1 = EmbeddingService._tokenize(text1)
        tokens2 = EmbeddingService._tokenize(text2)

        if not tokens1 or not tokens2:
            return 0.0

        # Calculate TF-IDF vectors
        vector1 = EmbeddingService._calculate_tfidf(tokens1, tokens2)
        vector2 = EmbeddingService._calculate_tfidf(tokens2, tokens1)

        # Calculate cosine similarity
        similarity = EmbeddingService._cosine_similarity(vector1, vector2)

        return round(similarity, 3)

    @staticmethod
    def calculate_similarity_to_samples(
        generated_text: str,
        sample_texts: List[str]
    ) -> Dict[str, Any]:
        """
        Calculate semantic similarity of generated text to sample texts.

        Args:
            generated_text: The generated content
            sample_texts: List of sample posts

        Returns:
            Dict containing:
            - avg_similarity: Average similarity to all samples
            - max_similarity: Highest similarity to any sample
            - min_similarity: Lowest similarity to any sample
            - similarities: List of individual similarities
        """
        if not sample_texts:
            return {
                "avg_similarity": 0.0,
                "max_similarity": 0.0,
                "min_similarity": 0.0,
                "similarities": [],
            }

        logger.info(f"[EmbeddingService] Calculating semantic similarity to {len(sample_texts)} samples")

        # Calculate similarity to each sample
        similarities = []
        for sample in sample_texts:
            sim = EmbeddingService.calculate_similarity(generated_text, sample)
            similarities.append(sim)

        # Aggregate
        avg_sim = sum(similarities) / len(similarities)
        max_sim = max(similarities)
        min_sim = min(similarities)

        logger.info(
            f"[EmbeddingService] Semantic similarity - Avg: {avg_sim:.3f}, Max: {max_sim:.3f}, Min: {min_sim:.3f}"
        )

        return {
            "avg_similarity": round(avg_sim, 3),
            "max_similarity": round(max_sim, 3),
            "min_similarity": round(min_sim, 3),
            "similarities": similarities,
        }

    @staticmethod
    def _tokenize(text: str) -> List[str]:
        """
        Tokenize text into words, removing URLs, mentions, hashtags.

        Args:
            text: Input text

        Returns:
            List of tokens (lowercase words)
        """
        # Remove URLs, mentions, hashtags
        text = re.sub(r'http\S+|www\S+|@\S+|#\S+', '', text)

        # Extract words (alphanumeric sequences)
        tokens = re.findall(r'\b[a-z]+\b', text.lower())

        # Remove common stop words (lightweight list)
        stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'been',
            'be', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
            'could', 'should', 'may', 'might', 'must', 'can', 'this', 'that',
            'these', 'those', 'it', 'its', 'they', 'their', 'them'
        }

        tokens = [t for t in tokens if t not in stop_words and len(t) > 2]

        return tokens

    @staticmethod
    def _calculate_tfidf(tokens: List[str], other_tokens: List[str]) -> Dict[str, float]:
        """
        Calculate TF-IDF vector for tokens.

        Args:
            tokens: Tokens from the text
            other_tokens: Tokens from the other text (for IDF calculation)

        Returns:
            Dict mapping term to TF-IDF score
        """
        # Term frequency (TF)
        tf = Counter(tokens)
        total_tokens = len(tokens)

        # Inverse document frequency (IDF) - simplified for 2-document comparison
        # IDF = log(total_docs / docs_containing_term)
        all_terms = set(tokens + other_tokens)
        idf = {}

        for term in all_terms:
            docs_with_term = 0
            if term in tokens:
                docs_with_term += 1
            if term in other_tokens:
                docs_with_term += 1

            # Add 1 to avoid division by zero
            idf[term] = math.log(2 / (docs_with_term + 1)) + 1

        # TF-IDF = TF * IDF
        tfidf = {}
        for term, count in tf.items():
            tfidf[term] = (count / total_tokens) * idf.get(term, 1.0)

        return tfidf

    @staticmethod
    def _cosine_similarity(vector1: Dict[str, float], vector2: Dict[str, float]) -> float:
        """
        Calculate cosine similarity between two TF-IDF vectors.

        Args:
            vector1: First TF-IDF vector
            vector2: Second TF-IDF vector

        Returns:
            Cosine similarity score (0 to 1)
        """
        # Get all unique terms
        all_terms = set(vector1.keys()) | set(vector2.keys())

        if not all_terms:
            return 0.0

        # Calculate dot product
        dot_product = sum(
            vector1.get(term, 0) * vector2.get(term, 0)
            for term in all_terms
        )

        # Calculate magnitudes
        magnitude1 = math.sqrt(sum(val ** 2 for val in vector1.values()))
        magnitude2 = math.sqrt(sum(val ** 2 for val in vector2.values()))

        # Avoid division by zero
        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0

        # Cosine similarity
        similarity = dot_product / (magnitude1 * magnitude2)

        # Ensure result is between 0 and 1
        return max(0.0, min(1.0, similarity))

    @staticmethod
    def get_topic_overlap(text1: str, text2: str) -> Dict[str, Any]:
        """
        Get topic/keyword overlap between two texts.

        Args:
            text1: First text
            text2: Second text

        Returns:
            Dict containing overlap metrics
        """
        tokens1 = set(EmbeddingService._tokenize(text1))
        tokens2 = set(EmbeddingService._tokenize(text2))

        if not tokens1 or not tokens2:
            return {
                "overlap_count": 0,
                "overlap_ratio": 0.0,
                "common_terms": [],
            }

        common = tokens1 & tokens2
        union = tokens1 | tokens2

        overlap_ratio = len(common) / len(union) if union else 0.0

        return {
            "overlap_count": len(common),
            "overlap_ratio": round(overlap_ratio, 3),
            "common_terms": sorted(list(common))[:10],  # Top 10 common terms
        }
