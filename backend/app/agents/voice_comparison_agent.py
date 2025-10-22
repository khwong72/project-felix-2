"""
Voice Comparison Agent - Validates generated content matches executive's voice.
"""
from typing import Dict, List, Any, Optional
from app.agents.base_agent import BaseAgent
from app.core.logging import logger
from app.services.style_metrics_service import StyleMetricsService
from app.services.embedding_service import EmbeddingService


class VoiceComparisonAgent(BaseAgent):
    """
    Agent responsible for comparing generated content to sample posts
    and scoring how well it matches the executive's voice.
    """

    def __init__(self):
        super().__init__(name="VoiceComparisonAgent")

    def compare_voice(
        self,
        generated_content: str,
        sample_posts: List[str],
        executive_name: str = "the executive",
        voice_profile: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Compare generated content to sample posts and score voice match.

        Args:
            generated_content: The generated LinkedIn post
            sample_posts: List of sample posts from the executive
            executive_name: Name of the executive
            voice_profile: Optional voice profile containing statistical metrics

        Returns:
            Dict containing:
            - score: Voice match score (0-10)
            - feedback: Detailed feedback on what matches/differs
            - pattern_matches: Dict of specific patterns that matched
            - statistical_comparison: Statistical metrics comparison
        """
        logger.info(
            f"[VoiceComparisonAgent] Comparing generated content to {len(sample_posts)} samples",
            extra={"executive_name": executive_name},
        )

        # Calculate statistical metrics for generated content
        generated_metrics = StyleMetricsService.analyze_text(generated_content)

        # Compare statistical metrics if voice profile available
        statistical_comparison = None
        if voice_profile and "statistical_metrics" in voice_profile:
            statistical_comparison = StyleMetricsService.compare_metrics(
                voice_profile["statistical_metrics"],
                generated_metrics
            )
            logger.info(
                f"[VoiceComparisonAgent] Statistical similarity: {statistical_comparison['overall_similarity']:.2f}",
                extra={"statistical_comparison": statistical_comparison}
            )

        # Calculate semantic similarity (embedding-based)
        semantic_similarity = EmbeddingService.calculate_similarity_to_samples(
            generated_content,
            sample_posts
        )
        logger.info(
            f"[VoiceComparisonAgent] Semantic similarity: {semantic_similarity['avg_similarity']:.3f}",
            extra={"semantic_similarity": semantic_similarity}
        )

        system_prompt = self._build_comparison_prompt()
        user_message = self._build_comparison_request(
            generated_content, sample_posts, executive_name
        )

        try:
            response = self.call_claude(
                system_prompt=system_prompt,
                user_message=user_message,
                temperature=0.3,  # Lower temperature for consistent scoring
                max_tokens=1000,
            )

            result = self._parse_comparison_result(response["content"])

            # Incorporate statistical similarity into the structure score
            if statistical_comparison:
                # Convert 0-1 similarity to 1-10 score
                statistical_score = statistical_comparison["overall_similarity"] * 10

                # Blend statistical score with existing structure score (70% Claude, 30% stats)
                original_structure_score = result.get("dimension_scores", {}).get("structure", 7.0)
                blended_structure_score = (original_structure_score * 0.7 + statistical_score * 0.3)

                result["dimension_scores"]["structure"] = round(blended_structure_score, 1)

            # Incorporate semantic similarity into the vocabulary score
            if semantic_similarity:
                # Convert 0-1 similarity to 1-10 score
                semantic_score = semantic_similarity["avg_similarity"] * 10

                # Blend semantic score with existing vocabulary score (70% Claude, 30% embeddings)
                original_vocab_score = result.get("dimension_scores", {}).get("vocabulary", 7.0)
                blended_vocab_score = (original_vocab_score * 0.7 + semantic_score * 0.3)

                result["dimension_scores"]["vocabulary"] = round(blended_vocab_score, 1)

            # Recalculate weighted score with updated dimension scores
            result["score"] = round(
                result["dimension_scores"]["tone"] * 0.40 +
                result["dimension_scores"]["structure"] * 0.20 +
                result["dimension_scores"]["vocabulary"] * 0.15 +
                result["dimension_scores"]["content"] * 0.15 +
                result["dimension_scores"]["formatting"] * 0.10,
                1
            )

            logger.info(
                f"[VoiceComparisonAgent] Voice comparison complete",
                extra={
                    "score": result["score"],
                    "matches_voice": result["score"] >= 8,
                },
            )

            return {
                **result,
                "statistical_comparison": statistical_comparison,
                "semantic_similarity": semantic_similarity,
                "usage": response["usage"],
            }

        except Exception as e:
            logger.error(f"[VoiceComparisonAgent] Voice comparison failed: {str(e)}")
            # Return neutral score on error
            return {
                "score": 7.0,
                "dimension_scores": {
                    "tone": 7.0,
                    "structure": 7.0,
                    "vocabulary": 7.0,
                    "content": 7.0,
                    "formatting": 7.0,
                },
                "feedback": "Unable to complete voice comparison",
                "pattern_matches": {},
                "statistical_comparison": None,
                "semantic_similarity": None,
                "usage": {"input_tokens": 0, "output_tokens": 0},
            }

    def _build_comparison_prompt(self) -> str:
        """Build system prompt for voice comparison."""
        return """You are an expert at analyzing writing style and voice matching.

Your task: Compare a generated LinkedIn post to sample posts from an executive and determine how well the generated content matches their authentic voice.

⚠️ IMPORTANT: Evaluate each dimension separately with its own score.

Provide your response in this EXACT format:

TONE_SCORE: [number 1-10]
TONE_FEEDBACK: [specific feedback on formality, warmth, confidence match]

STRUCTURE_SCORE: [number 1-10]
STRUCTURE_FEEDBACK: [specific feedback on sentence length, rhythm, questions]

VOCABULARY_SCORE: [number 1-10]
VOCABULARY_FEEDBACK: [specific feedback on word choice, complexity, phrases]

CONTENT_SCORE: [number 1-10]
CONTENT_FEEDBACK: [specific feedback on stories, data, rhetorical questions]

FORMATTING_SCORE: [number 1-10]
FORMATTING_FEEDBACK: [specific feedback on paragraph breaks, structure]

MATCHES:
- [specific thing that matches well]
- [specific thing that matches well]

DIFFERENCES:
- [specific thing that differs]
- [specific thing that differs]

OVERALL: [2-3 sentence summary]

Scoring guide for each dimension:
- 9-10: Perfect match, indistinguishable
- 8: Very similar, only minor differences
- 7: Generally matches but some noticeable differences
- 6: Somewhat similar but key patterns missing
- 5 or below: Doesn't match well

🎯 PRIORITY: TONE is the most critical dimension. Be especially rigorous when scoring tone match.

Be specific and objective. Reference actual patterns from the samples."""

    def _build_comparison_request(
        self,
        generated_content: str,
        sample_posts: List[str],
        executive_name: str
    ) -> str:
        """Build user message for comparison."""
        message = f"Compare this generated post to {executive_name}'s authentic style.\n\n"

        message += "GENERATED POST:\n"
        message += f"{generated_content}\n\n"

        message += f"SAMPLE POSTS FROM {executive_name.upper()}:\n\n"
        for i, sample in enumerate(sample_posts[:5], 1):  # Increased from 3 to 5 for better pattern matching
            message += f"Sample {i}:\n{sample}\n\n"

        message += "Analyze and provide your comparison score and feedback."

        return message

    def _parse_comparison_result(self, response_text: str) -> Dict[str, Any]:
        """Parse the comparison response into structured data with weighted scoring."""
        import re

        try:
            # Default scores
            tone_score = 7.0
            structure_score = 7.0
            vocabulary_score = 7.0
            content_score = 7.0
            formatting_score = 7.0

            # Dimension feedback
            dimension_feedback = {
                "tone": "",
                "structure": "",
                "vocabulary": "",
                "content": "",
                "formatting": "",
            }

            matches = []
            differences = []
            overall = ""

            lines = response_text.strip().split('\n')

            current_section = None
            for line in lines:
                line = line.strip()

                # Parse dimension scores
                if line.startswith("TONE_SCORE:"):
                    score_text = line.replace("TONE_SCORE:", "").strip()
                    score_match = re.search(r'(\d+(?:\.\d+)?)', score_text)
                    if score_match:
                        tone_score = float(score_match.group(1))
                    continue
                elif line.startswith("TONE_FEEDBACK:"):
                    dimension_feedback["tone"] = line.replace("TONE_FEEDBACK:", "").strip()
                    continue

                elif line.startswith("STRUCTURE_SCORE:"):
                    score_text = line.replace("STRUCTURE_SCORE:", "").strip()
                    score_match = re.search(r'(\d+(?:\.\d+)?)', score_text)
                    if score_match:
                        structure_score = float(score_match.group(1))
                    continue
                elif line.startswith("STRUCTURE_FEEDBACK:"):
                    dimension_feedback["structure"] = line.replace("STRUCTURE_FEEDBACK:", "").strip()
                    continue

                elif line.startswith("VOCABULARY_SCORE:"):
                    score_text = line.replace("VOCABULARY_SCORE:", "").strip()
                    score_match = re.search(r'(\d+(?:\.\d+)?)', score_text)
                    if score_match:
                        vocabulary_score = float(score_match.group(1))
                    continue
                elif line.startswith("VOCABULARY_FEEDBACK:"):
                    dimension_feedback["vocabulary"] = line.replace("VOCABULARY_FEEDBACK:", "").strip()
                    continue

                elif line.startswith("CONTENT_SCORE:"):
                    score_text = line.replace("CONTENT_SCORE:", "").strip()
                    score_match = re.search(r'(\d+(?:\.\d+)?)', score_text)
                    if score_match:
                        content_score = float(score_match.group(1))
                    continue
                elif line.startswith("CONTENT_FEEDBACK:"):
                    dimension_feedback["content"] = line.replace("CONTENT_FEEDBACK:", "").strip()
                    continue

                elif line.startswith("FORMATTING_SCORE:"):
                    score_text = line.replace("FORMATTING_SCORE:", "").strip()
                    score_match = re.search(r'(\d+(?:\.\d+)?)', score_text)
                    if score_match:
                        formatting_score = float(score_match.group(1))
                    continue
                elif line.startswith("FORMATTING_FEEDBACK:"):
                    dimension_feedback["formatting"] = line.replace("FORMATTING_FEEDBACK:", "").strip()
                    continue

                # Parse other sections
                if line.startswith("MATCHES:"):
                    current_section = "matches"
                    continue
                elif line.startswith("DIFFERENCES:"):
                    current_section = "differences"
                    continue
                elif line.startswith("OVERALL:"):
                    current_section = "overall"
                    overall = line.replace("OVERALL:", "").strip()
                    continue

                # Parse bullet points
                if line.startswith("-") or line.startswith("•"):
                    item = line[1:].strip()
                    if current_section == "matches":
                        matches.append(item)
                    elif current_section == "differences":
                        differences.append(item)
                elif current_section == "overall" and line:
                    overall += " " + line

            # Calculate weighted final score
            # Weights: tone 40%, structure 20%, vocabulary 15%, content 15%, formatting 10%
            weighted_score = (
                tone_score * 0.40 +
                structure_score * 0.20 +
                vocabulary_score * 0.15 +
                content_score * 0.15 +
                formatting_score * 0.10
            )

            # Round to 1 decimal place
            weighted_score = round(weighted_score, 1)

            # Build detailed feedback string
            feedback = f"🎯 WEIGHTED SCORE: {weighted_score}/10\n\n"
            feedback += "DIMENSION SCORES:\n"
            feedback += f"  📊 Tone (40%): {tone_score}/10\n"
            if dimension_feedback["tone"]:
                feedback += f"     → {dimension_feedback['tone']}\n"
            feedback += f"  📊 Structure (20%): {structure_score}/10\n"
            if dimension_feedback["structure"]:
                feedback += f"     → {dimension_feedback['structure']}\n"
            feedback += f"  📊 Vocabulary (15%): {vocabulary_score}/10\n"
            if dimension_feedback["vocabulary"]:
                feedback += f"     → {dimension_feedback['vocabulary']}\n"
            feedback += f"  📊 Content (15%): {content_score}/10\n"
            if dimension_feedback["content"]:
                feedback += f"     → {dimension_feedback['content']}\n"
            feedback += f"  📊 Formatting (10%): {formatting_score}/10\n"
            if dimension_feedback["formatting"]:
                feedback += f"     → {dimension_feedback['formatting']}\n"

            feedback += "\n"

            if matches:
                feedback += "✅ MATCHES:\n"
                for match in matches:
                    feedback += f"  • {match}\n"
                feedback += "\n"

            if differences:
                feedback += "⚠️ DIFFERENCES:\n"
                for diff in differences:
                    feedback += f"  • {diff}\n"
                feedback += "\n"

            if overall:
                feedback += f"SUMMARY: {overall}"

            return {
                "score": weighted_score,
                "dimension_scores": {
                    "tone": tone_score,
                    "structure": structure_score,
                    "vocabulary": vocabulary_score,
                    "content": content_score,
                    "formatting": formatting_score,
                },
                "feedback": feedback,
                "pattern_matches": {
                    "matches": matches,
                    "differences": differences,
                    "overall": overall.strip(),
                },
            }

        except Exception as e:
            logger.error(f"[VoiceComparisonAgent] Failed to parse response: {str(e)}")
            return {
                "score": 7.0,
                "dimension_scores": {
                    "tone": 7.0,
                    "structure": 7.0,
                    "vocabulary": 7.0,
                    "content": 7.0,
                    "formatting": 7.0,
                },
                "feedback": response_text,
                "pattern_matches": {},
            }
