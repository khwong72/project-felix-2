"""
Fact Checker Agent - Extracts and verifies claims in content.
"""
from app.core.utils import parse_json_from_response
from app.agents.base_agent import BaseAgent
from app.core.logging import logger
from typing import List, Dict, Any, Optional


class FactCheckerAgent(BaseAgent):
    """
    Agent responsible for extracting and verifying factual claims.
    """

    def __init__(self):
        super().__init__(name="FactCheckerAgent")

    def check_facts(
        self,
        content: str,
        sources: Optional[List[Dict[str, str]]] = None
    ) -> Dict[str, Any]:
        """
        Extract and verify factual claims from content.

        Now enhanced with source validation: If sources are provided from research,
        cross-reference claims against those sources for better confidence scoring.

        Args:
            content: The content to fact-check
            sources: Optional list of source dicts from research (with url, title, snippet)

        Returns:
            Dict containing extracted facts, confidence scores, and source mappings
        """
        logger.info(
            f"[FactCheckerAgent] Checking facts in content",
            extra={"has_sources": sources is not None and len(sources) > 0}
        )

        # Build system prompt based on whether we have sources
        if sources and len(sources) > 0:
            system_prompt = """You are a fact-checking analyst. Your task is to extract verifiable factual claims from LinkedIn posts and validate them against provided sources.

For each claim you identify:
1. Extract the specific factual statement
2. Check if it can be verified by the provided research sources
3. Assign confidence based on source validation (0.0 to 1.0)
4. Include the source URL if the claim is supported by a source

CONFIDENCE SCORING WITH SOURCES:
- HIGH (0.8-1.0): Claim is directly supported by provided sources
- MEDIUM (0.5-0.7): Claim is partially supported or relates to source information
- LOW (0.0-0.4): Claim not found in sources or contradicts them

Return your analysis as a JSON array:
[
  {
    "claim": "The specific factual claim",
    "confidence": 0.85,
    "type": "statistic|company|trend|opinion",
    "verification_note": "How this was verified or what's needed",
    "source_url": "URL from sources that supports this claim (if any)"
  }
]

Extract 3-5 key claims. If there are no factual claims, return an empty array []."""

            # Format sources for Claude
            sources_text = "\n\nAVAILABLE RESEARCH SOURCES:\n"
            for i, source in enumerate(sources, 1):
                # Handle both string sources and dict sources
                if isinstance(source, str):
                    sources_text += f"\n[{i}] {source}\n"
                elif isinstance(source, dict):
                    sources_text += f"\n[{i}] {source.get('title', 'Untitled')}"
                    sources_text += f"\n    URL: {source.get('url', 'N/A')}"
                    if source.get('snippet'):
                        sources_text += f"\n    Excerpt: {source['snippet']}"
                    sources_text += "\n"
                else:
                    sources_text += f"\n[{i}] {str(source)}\n"

            user_message = f"""Extract and analyze factual claims from this LinkedIn post, validating against the provided sources:

CONTENT TO FACT-CHECK:
{content}
{sources_text}

Return JSON array of claims with confidence scores and source URLs where applicable."""

        else:
            # Original system prompt when no sources available
            system_prompt = """You are a fact-checking analyst. Your task is to extract verifiable factual claims from LinkedIn posts.

For each claim you identify:
1. Extract the specific factual statement
2. Assess how verifiable it is (0.0 to 1.0 confidence)
3. Note what would be needed to verify it

HIGH CONFIDENCE (0.8-1.0):
- Specific statistics or data points
- Named companies, products, or people
- Historical events or dates
- Published research or studies

MEDIUM CONFIDENCE (0.5-0.7):
- Industry trends (could be verified with research)
- General business practices
- Technology capabilities

LOW CONFIDENCE (0.0-0.4):
- Opinions or predictions
- Vague statements
- Unverifiable claims

Return your analysis as a JSON array:
[
  {
    "claim": "The specific factual claim",
    "confidence": 0.85,
    "type": "statistic|company|trend|opinion",
    "verification_note": "How this could be verified"
  }
]

Extract 3-5 key claims. If there are no factual claims, return an empty array []."""

            user_message = f"""Extract and analyze factual claims from this LinkedIn post:

{content}

Return JSON array of claims with confidence scores."""

        try:
            response = self.call_claude(
                system_prompt=system_prompt,
                user_message=user_message,
                temperature=0.3,
                max_tokens=1500,
            )

            result = response["content"].strip()

            claims = parse_json_from_response(result, self.name) or []

            # Calculate average confidence
            if claims:
                avg_confidence = sum(c.get("confidence", 0.5) for c in claims) / len(claims)
            else:
                avg_confidence = 1.0  # No claims means no risk of false info

            logger.info(
                f"[FactCheckerAgent] Fact check complete",
                extra={
                    "claims_found": len(claims),
                    "avg_confidence": avg_confidence,
                },
            )

            return {
                "claims": claims,
                "average_confidence": avg_confidence,
                "usage": response["usage"],
            }

        except Exception as e:
            logger.error(f"[FactCheckerAgent] Fact checking failed: {str(e)}")
            # Return safe fallback
            return {
                "claims": [],
                "average_confidence": 0.7,
                "usage": {"input_tokens": 0, "output_tokens": 0},
            }
