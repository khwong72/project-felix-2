"""
Research Agent - Gathers insights and context on topics.
Hybrid approach: Perplexity for real-time data + Claude for synthesis.
"""
from app.core.utils import parse_json_from_response
from app.agents.base_agent import BaseAgent
from app.services.perplexity_service import PerplexityService
from app.core.logging import logger
from typing import Dict, Any


class ResearchAgent(BaseAgent):
    """
    Agent responsible for researching topics and gathering insights.
    Uses hybrid approach: Perplexity API for current data, Claude for synthesis.
    """

    def __init__(self):
        super().__init__(name="ResearchAgent")
        self.perplexity = PerplexityService()

    def research(self, topic: str) -> Dict[str, Any]:
        """
        Research a topic and generate insights using hybrid approach.

        Step 1: Query Perplexity for real-time data and sources
        Step 2: Use Claude to synthesize insights from Perplexity results
        Step 3: Return insights with source citations

        Args:
            topic: The topic to research

        Returns:
            Dict containing insights, sources, and usage
        """
        logger.info(f"[ResearchAgent] Starting hybrid research on topic: {topic}")

        try:
            # STEP 1: Get real-time data from Perplexity
            logger.info("[ResearchAgent] Step 1: Querying Perplexity for current data")

            perplexity_query = f"""Research the following topic for LinkedIn content creation:

Topic: {topic}

Provide:
- Current trends and recent developments
- Specific statistics, data points, or case studies
- Key companies, people, or technologies involved
- Real-world business applications
- Recent news or insights (preferably from the last 6 months)

Focus on information that would be valuable for business professionals on LinkedIn."""

            perplexity_result = self.perplexity.search(
                query=perplexity_query,
                temperature=0.2,  # Lower temperature for factual research
                max_tokens=1500,
            )

            perplexity_data = perplexity_result["content"]
            sources = perplexity_result["sources"]
            perplexity_usage = perplexity_result["usage"]

            logger.info(
                f"[ResearchAgent] Perplexity search complete",
                extra={"sources_found": len(sources)},
            )

            # STEP 2: Use Claude to synthesize insights from Perplexity data
            logger.info("[ResearchAgent] Step 2: Using Claude to synthesize insights")

            system_prompt = """You are a research analyst specializing in business and technology topics.

You will receive research data gathered from current sources. Your task is to synthesize this into 3-5 key insights for LinkedIn content.

For each insight:
- Provide a clear, specific point based on the research data
- Include relevant context, statistics, or examples from the sources
- Make it actionable and relevant to business professionals
- Cite specific data points when available

Format your response as a JSON array of insights:
[
  {
    "insight": "Clear statement of the insight",
    "context": "Supporting details with specific data/examples from sources",
    "relevance": "Why this matters to business professionals"
  }
]

Be concise but informative. Focus on the most current and impactful information."""

            user_message = f"""Research topic: {topic}

Here is current research data from multiple sources:

{perplexity_data}

Synthesize this into 3-5 key insights that would help create engaging, authentic LinkedIn content.
Focus on the most recent and relevant information."""

            claude_response = self.call_claude(
                system_prompt=system_prompt,
                user_message=user_message,
                temperature=0.7,
                max_tokens=2048,
            )

            content = claude_response["content"]
            claude_usage = claude_response["usage"]

            insights = parse_json_from_response(content, self.name)
            if insights is None:
                insights = [
                    {
                        "insight": content,
                        "context": "Research findings from current sources",
                        "relevance": "Provides valuable perspective on the topic",
                    }
                ]

            # Combine usage from both APIs
            total_usage = {
                "input_tokens": perplexity_usage["input_tokens"] + claude_usage["input_tokens"],
                "output_tokens": perplexity_usage["output_tokens"] + claude_usage["output_tokens"],
                "perplexity_tokens": perplexity_usage["total_tokens"],
                "claude_tokens": claude_usage["input_tokens"] + claude_usage["output_tokens"],
            }

            logger.info(
                f"[ResearchAgent] Hybrid research complete",
                extra={
                    "insights_count": len(insights),
                    "sources_count": len(sources),
                    "total_tokens": total_usage["input_tokens"] + total_usage["output_tokens"],
                },
            )

            return {
                "topic": topic,
                "insights": insights,
                "sources": sources,
                "usage": total_usage,
                "perplexity_data": perplexity_data,  # Store raw data for debugging
            }

        except Exception as e:
            logger.error(
                f"[ResearchAgent] Hybrid research failed: {str(e)}",
                exc_info=True
            )
            # Return minimal fallback
            return {
                "topic": topic,
                "insights": [{
                    "insight": f"Analysis of {topic}",
                    "context": "General business perspective",
                    "relevance": "Important for industry professionals"
                }],
                "sources": [],
                "usage": {"input_tokens": 0, "output_tokens": 0},
            }
