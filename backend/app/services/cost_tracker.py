"""
Cost Tracker - Track API usage and costs.
Supports multiple services: Claude and Perplexity with different pricing.
"""
from typing import Dict, Any
from datetime import datetime
from app.core.supabase import get_supabase
from app.core.logging import logger


# Pricing per 1M tokens (as of Jan 2025)
PRICING = {
    "claude": {
        "input": 3.00,   # $3.00 / 1M tokens
        "output": 15.00,  # $15.00 / 1M tokens
    },
    "perplexity": {
        "input": 1.00,   # $1.00 / 1M tokens
        "output": 1.00,  # $1.00 / 1M tokens
    },
}


class CostTracker:
    """
    Service for tracking API usage and costs across multiple services.
    Supports Claude (for agents) and Perplexity (for research).
    """

    def __init__(self):
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.agent_costs = {}
        self.service_costs = {
            "claude": {"input_tokens": 0, "output_tokens": 0},
            "perplexity": {"input_tokens": 0, "output_tokens": 0},
        }

    def add_usage(self, agent_name: str, usage: Dict[str, int], service: str = "claude"):
        """
        Add token usage from an agent or service.

        Args:
            agent_name: Name of the agent or service
            usage: Dict with input_tokens and output_tokens
            service: The service used ("claude" or "perplexity")
        """
        input_tokens = usage.get("input_tokens", 0)
        output_tokens = usage.get("output_tokens", 0)

        self.total_input_tokens += input_tokens
        self.total_output_tokens += output_tokens

        # Track by agent/service name
        if agent_name not in self.agent_costs:
            self.agent_costs[agent_name] = {
                "input_tokens": 0,
                "output_tokens": 0,
                "service": service,
            }

        self.agent_costs[agent_name]["input_tokens"] += input_tokens
        self.agent_costs[agent_name]["output_tokens"] += output_tokens

        # Track by service type for pricing
        if service in self.service_costs:
            self.service_costs[service]["input_tokens"] += input_tokens
            self.service_costs[service]["output_tokens"] += output_tokens

    def calculate_cost(self) -> float:
        """
        Calculate total cost in USD across all services.

        Uses service-specific pricing:
        - Claude: $3.00 input, $15.00 output per 1M tokens
        - Perplexity: $1.00 input, $1.00 output per 1M tokens

        Returns:
            Total cost in USD
        """
        total_cost = 0.0

        for service, tokens in self.service_costs.items():
            if service in PRICING:
                input_cost = (tokens["input_tokens"] / 1_000_000) * PRICING[service]["input"]
                output_cost = (tokens["output_tokens"] / 1_000_000) * PRICING[service]["output"]
                total_cost += input_cost + output_cost

        return total_cost

    def get_service_breakdown(self) -> Dict[str, Dict[str, float]]:
        """
        Get cost breakdown by service.

        Returns:
            Dict with cost details per service
        """
        breakdown = {}

        for service, tokens in self.service_costs.items():
            if service in PRICING:
                input_cost = (tokens["input_tokens"] / 1_000_000) * PRICING[service]["input"]
                output_cost = (tokens["output_tokens"] / 1_000_000) * PRICING[service]["output"]
                breakdown[service] = {
                    "input_tokens": tokens["input_tokens"],
                    "output_tokens": tokens["output_tokens"],
                    "input_cost_usd": round(input_cost, 4),
                    "output_cost_usd": round(output_cost, 4),
                    "total_cost_usd": round(input_cost + output_cost, 4),
                }

        return breakdown

    def get_summary(self) -> Dict[str, Any]:
        """
        Get cost summary with service breakdown.

        Returns:
            Dict with token usage, costs, and breakdowns
        """
        return {
            "total_input_tokens": self.total_input_tokens,
            "total_output_tokens": self.total_output_tokens,
            "total_tokens": self.total_input_tokens + self.total_output_tokens,
            "total_cost_usd": round(self.calculate_cost(), 4),
            "agent_breakdown": self.agent_costs,
            "service_breakdown": self.get_service_breakdown(),
        }

    async def save_to_database(
        self,
        executive_id: int,
        generation_metadata: Dict[str, Any],
    ):
        """
        Save cost tracking data to database.

        Args:
            executive_id: UUID of the executive
            generation_metadata: Metadata about the generation
        """
        try:
            supabase = get_supabase()

            cost_data = {
                "executive_id": str(executive_id),
                "input_tokens": self.total_input_tokens,
                "output_tokens": self.total_output_tokens,
                "total_cost_usd": self.calculate_cost(),
                "agent_breakdown": self.agent_costs,
                "service_breakdown": self.get_service_breakdown(),
                "metadata": generation_metadata,
                "timestamp": datetime.utcnow().isoformat(),
            }

            # Save to cost_tracking table
            result = supabase.table("cost_tracking").insert(cost_data).execute()

            logger.info(
                "[CostTracker] Cost data saved to database",
                extra={
                    "executive_id": str(executive_id),
                    "total_cost": round(self.calculate_cost(), 4),
                },
            )

        except Exception as e:
            # Silently fail if cost_tracking table schema is incompatible
            logger.debug(
                f"[CostTracker] Failed to save cost data (non-critical): {str(e)}",
                exc_info=True,
            )
            # Don't fail the whole generation if cost tracking fails
