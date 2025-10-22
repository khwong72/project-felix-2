"""
Voice Analysis Agent - Extracts detailed voice profile from executive's sample posts.
"""
import json
from typing import List, Dict, Any
from app.core.utils import parse_json_from_response
from app.agents.base_agent import BaseAgent
from app.core.logging import logger
from app.services.style_metrics_service import StyleMetricsService


class VoiceAnalysisAgent(BaseAgent):
    """
    Agent responsible for analyzing executive's sample posts
    and extracting detailed voice fingerprint for style matching.
    """

    def __init__(self):
        super().__init__(name="VoiceAnalysisAgent")

    def analyze_voice(self, sample_posts: List[str], executive_name: str = "the executive") -> Dict[str, Any]:
        """
        Analyze sample posts and extract comprehensive voice profile.

        Args:
            sample_posts: List of sample post content strings
            executive_name: Name of the executive for context

        Returns:
            Dict containing detailed voice profile
        """
        if not sample_posts or len(sample_posts) == 0:
            logger.warning("[VoiceAnalysisAgent] No sample posts provided")
            return self._get_default_profile()

        logger.info(
            f"[VoiceAnalysisAgent] Analyzing voice from {len(sample_posts)} sample posts",
            extra={"sample_count": len(sample_posts)},
        )

        system_prompt = self._build_analysis_prompt()
        user_message = self._build_analysis_request(sample_posts, executive_name)

        try:
            response = self.call_claude(
                system_prompt=system_prompt,
                user_message=user_message,
                temperature=0.3,  # Lower temperature for consistent analysis
                max_tokens=2500,
            )

            # Parse JSON response
            analysis_text = response["content"].strip()

            voice_profile = parse_json_from_response(analysis_text, self.name)
            if voice_profile is None:
                return self._get_default_profile()

            # Calculate statistical metrics from sample posts
            logger.info("[VoiceAnalysisAgent] Calculating statistical metrics from samples")
            statistical_metrics = StyleMetricsService.analyze_samples(sample_posts)

            # Add statistical metrics to voice profile
            voice_profile["statistical_metrics"] = statistical_metrics

            logger.info(
                "[VoiceAnalysisAgent] Voice analysis complete",
                extra={
                    "tone_markers": voice_profile.get("tone_markers", []),
                    "avg_sentence_length": statistical_metrics["sentence_stats"]["avg_sentence_length"],
                    "avg_word_length": statistical_metrics["word_stats"]["avg_word_length"],
                    "lexical_diversity": statistical_metrics["lexical_stats"]["avg_lexical_diversity"],
                },
            )

            return {
                "profile": voice_profile,
                "usage": response["usage"],
                "sample_count": len(sample_posts),
            }

        except json.JSONDecodeError as e:
            logger.error(f"[VoiceAnalysisAgent] Failed to parse JSON response: {str(e)}")
            # Return default profile on parse error
            return self._get_default_profile()
        except Exception as e:
            logger.error(f"[VoiceAnalysisAgent] Voice analysis failed: {str(e)}")
            return self._get_default_profile()

    def _build_analysis_prompt(self) -> str:
        """Build system prompt for voice analysis."""
        return """You are an expert writing style analyst. Your job is to analyze LinkedIn posts and extract a comprehensive voice profile that can be used to replicate the author's unique style.

Analyze the provided posts deeply and extract specific, actionable patterns.

IMPORTANT: Return ONLY a valid JSON object with this exact structure:

{
  "tone": {
    "formality_score": 7,
    "warmth_score": 8,
    "confidence_score": 9,
    "markers": ["professional", "conversational", "confident"],
    "examples": {
      "formal_phrases": ["I believe", "Our research shows"],
      "casual_phrases": ["Here's the thing", "Let's be honest"],
      "signature_phrases": ["At the end of the day", "Bottom line"]
    },
    "contractions_usage": "frequent",
    "passive_voice_usage": "rare"
  },
  "sentence_structure": {
    "avg_length": 15.5,
    "length_range": "10-25",
    "uses_questions": true,
    "question_frequency": "1-2 per post",
    "uses_short_punchy": true,
    "uses_long_flowing": false,
    "paragraph_style": "short with line breaks"
  },
  "vocabulary": {
    "level": "accessible with technical terms",
    "common_phrases": ["phrase1", "phrase2", "phrase3"],
    "favorite_words": ["word1", "word2", "word3"],
    "uses_metaphors": true,
    "uses_jargon": true,
    "jargon_examples": ["term1", "term2"]
  },
  "content_patterns": {
    "tells_stories": true,
    "uses_data": true,
    "data_style": "percentages and specific numbers",
    "uses_rhetorical_questions": true,
    "uses_calls_to_action": true,
    "opening_style": "personal anecdote or question",
    "closing_style": "call to action or thought-provoking question"
  },
  "formatting": {
    "line_breaks_frequency": "after each 1-2 sentences",
    "uses_emojis": false,
    "uses_bullet_points": false,
    "uses_hashtags": true,
    "hashtag_count": "2-3",
    "uses_numbered_lists": false
  },
  "voice_summary": "2-3 sentence description of the overall writing style",
  "specific_instructions": [
    "instruction1",
    "instruction2",
    "instruction3"
  ]
}

Focus on:

1. TONE SCORING (CRITICAL - Most Important):
   - formality_score (1-10): 1=very casual/slang, 5=balanced, 10=very formal/corporate
   - warmth_score (1-10): 1=cold/distant, 5=neutral, 10=very warm/personal
   - confidence_score (1-10): 1=uncertain/humble, 5=balanced, 10=very confident/assertive
   - Extract ACTUAL phrases they use that indicate formality level
   - Note their contractions usage: "never" / "rare" / "occasional" / "frequent"
   - Note their passive voice: "never" / "rare" / "occasional" / "frequent"

2. SENTENCE PATTERNS: Actual length stats, variety, rhythm

3. VOCABULARY: Specific words and phrases they repeat

4. STRUCTURE: How they open, develop, and close posts

5. FORMATTING: Specific visual patterns

TONE IS THE #1 PRIORITY - Get the formality/warmth/confidence scores as accurate as possible.

Be extremely specific. Don't say "uses questions" - say "opens with a question 80% of the time, then answers it in the next 2-3 sentences."

Return ONLY the JSON, no additional text."""

    def _build_analysis_request(self, sample_posts: List[str], executive_name: str) -> str:
        """Build user message with sample posts to analyze."""
        message = f"Analyze these LinkedIn posts from {executive_name} and extract their voice profile.\n\n"
        message += "FOCUS ON TONE: Pay special attention to formality level, warmth, and confidence. Look for patterns in word choice, contractions, and sentence structure that indicate these dimensions.\n\n"
        message += "SAMPLE POSTS:\n\n"

        for i, post in enumerate(sample_posts[:15], 1):  # Max 15 samples (increased from 5 for better pattern detection)
            message += f"--- POST {i} ---\n{post}\n\n"

        message += "\nProvide the complete voice profile as JSON."

        return message

    def _get_default_profile(self) -> Dict[str, Any]:
        """Return a default voice profile when analysis fails or no samples exist."""
        return {
            "profile": {
                "tone": {
                    "formality_score": 6,
                    "warmth_score": 7,
                    "confidence_score": 7,
                    "markers": ["professional", "thoughtful", "authentic"],
                    "examples": {
                        "formal_phrases": [],
                        "casual_phrases": [],
                        "signature_phrases": []
                    },
                    "contractions_usage": "occasional",
                    "passive_voice_usage": "rare"
                },
                "sentence_structure": {
                    "avg_length": 15,
                    "length_range": "10-20",
                    "uses_questions": True,
                    "question_frequency": "1-2 per post",
                    "uses_short_punchy": True,
                    "uses_long_flowing": True,
                    "paragraph_style": "mixed short and medium paragraphs"
                },
                "vocabulary": {
                    "level": "professional but accessible",
                    "common_phrases": [],
                    "favorite_words": [],
                    "uses_metaphors": True,
                    "uses_jargon": False,
                    "jargon_examples": []
                },
                "content_patterns": {
                    "tells_stories": True,
                    "uses_data": False,
                    "data_style": "occasional statistics",
                    "uses_rhetorical_questions": True,
                    "uses_calls_to_action": True,
                    "opening_style": "engaging hook",
                    "closing_style": "thought-provoking ending"
                },
                "formatting": {
                    "line_breaks_frequency": "moderate",
                    "uses_emojis": False,
                    "uses_bullet_points": False,
                    "uses_hashtags": False,
                    "hashtag_count": "0",
                    "uses_numbered_lists": False
                },
                "voice_summary": "Professional and authentic voice with clear, engaging communication. Balances accessibility with expertise.",
                "specific_instructions": [
                    "Use clear, direct language",
                    "Mix sentence lengths for variety",
                    "Include personal insights and opinions",
                    "Keep tone professional but warm"
                ]
            },
            "statistical_metrics": StyleMetricsService._get_default_metrics(),
            "usage": {"input_tokens": 0, "output_tokens": 0},
            "sample_count": 0,
        }
