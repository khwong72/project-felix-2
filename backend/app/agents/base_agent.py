"""
Base agent class for Claude API interactions.
"""
from typing import Dict, Any, Optional
from anthropic import Anthropic
from app.core.config import settings
from app.core.logging import logger


class BaseAgent:
    DEFAULT_MODEL = "claude-sonnet-4-20250514"
    """
    Base class for all agents. Wraps Claude API calls with error handling and token tracking.
    """

    def __init__(self, name: str, model: Optional[str] = None):
        """
        Initialize base agent.

        Args:
            name: Agent name for logging
            model: Claude model to use
        """
        self.name = name
        self.model = model or self.DEFAULT_MODEL
        self.client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.total_input_tokens = 0
        self.total_output_tokens = 0

    def call_claude(
        self,
        system_prompt: str,
        user_message: str,
        temperature: float = 1.0,
        max_tokens: int = 4096,
    ) -> Dict[str, Any]:
        """
        Make a call to Claude API.

        Args:
            system_prompt: System instructions for Claude
            user_message: User message/prompt
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens in response

        Returns:
            Dict with 'content' and 'usage' keys

        Raises:
            Exception: If API call fails after retries
        """
        try:
            logger.info(
                f"[{self.name}] Calling Claude API",
                extra={
                    "model": self.model,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                },
            )

            response = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system_prompt,
                messages=[{"role": "user", "content": user_message}],
            )

            # Extract content
            content = response.content[0].text

            # Track token usage
            input_tokens = response.usage.input_tokens
            output_tokens = response.usage.output_tokens
            self.total_input_tokens += input_tokens
            self.total_output_tokens += output_tokens

            logger.info(
                f"[{self.name}] Claude API call successful",
                extra={
                    "input_tokens": input_tokens,
                    "output_tokens": output_tokens,
                    "total_input": self.total_input_tokens,
                    "total_output": self.total_output_tokens,
                },
            )

            return {
                "content": content,
                "usage": {
                    "input_tokens": input_tokens,
                    "output_tokens": output_tokens,
                },
            }

        except Exception as e:
            logger.error(
                f"[{self.name}] Claude API call failed: {str(e)}", exc_info=True
            )
            raise

    def get_token_usage(self) -> Dict[str, int]:
        """
        Get total token usage for this agent.

        Returns:
            Dict with input and output token counts
        """
        return {
            "input_tokens": self.total_input_tokens,
            "output_tokens": self.total_output_tokens,
            "total_tokens": self.total_input_tokens + self.total_output_tokens,
        }

    def calculate_cost(self) -> float:
        """
        Calculate cost in USD based on token usage.

        Claude Sonnet 4 pricing (as of Jan 2025):
        - Input: $3.00 / 1M tokens
        - Output: $15.00 / 1M tokens

        Returns:
            Cost in USD
        """
        input_cost = (self.total_input_tokens / 1_000_000) * 3.00
        output_cost = (self.total_output_tokens / 1_000_000) * 15.00
        return input_cost + output_cost
