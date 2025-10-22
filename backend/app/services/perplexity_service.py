"""
Perplexity API Service - Handles web research using Perplexity API.
"""
import httpx
import time
from typing import Dict, Any, List, Optional
from app.core.config import settings
from app.core.logging import logger


class PerplexityService:
    """Service for interacting with Perplexity API for web research."""

    def __init__(self):
        self.api_key = settings.PERPLEXITY_API_KEY
        self.base_url = "https://api.perplexity.ai"
        self.model = settings.PERPLEXITY_MODEL
        self.max_tokens = settings.PERPLEXITY_MAX_TOKENS

    def search(
        self,
        query: str,
        temperature: float = 0.2,
        max_tokens: Optional[int] = None,
        max_retries: int = 2,
    ) -> Dict[str, Any]:
        """
        Search using Perplexity API with retry logic.

        Args:
            query: The search query
            temperature: Temperature for response generation (0-1)
            max_tokens: Maximum tokens for response (optional)
            max_retries: Maximum number of retry attempts on timeout (default: 2)

        Returns:
            Dict containing:
                - content: The response content
                - sources: List of source URLs
                - usage: Token usage information
        """
        if max_tokens is None:
            max_tokens = self.max_tokens

        logger.info(f"[PerplexityService] Searching with query: {query[:100]}...")

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": "You are a helpful research assistant that provides accurate, current information with citations.",
                },
                {"role": "user", "content": query},
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
            "return_citations": True,
            "return_images": False,
        }

        # Retry loop with exponential backoff
        for attempt in range(max_retries + 1):
            try:
                with httpx.Client(timeout=60.0) as client:
                    response = client.post(
                        f"{self.base_url}/chat/completions", headers=headers, json=payload
                    )
                    response.raise_for_status()

                data = response.json()

                # Extract response content
                content = data["choices"][0]["message"]["content"]

                # Extract sources/citations if available
                sources = []
                citations = data.get("citations", [])
                if citations:
                    sources = citations

                # Some models return sources in the message
                message_citations = data["choices"][0]["message"].get("citations", [])
                if message_citations:
                    sources.extend(message_citations)

                # Get usage information
                usage = data.get("usage", {})
                usage_info = {
                    "input_tokens": usage.get("prompt_tokens", 0),
                    "output_tokens": usage.get("completion_tokens", 0),
                    "total_tokens": usage.get("total_tokens", 0),
                }

                logger.info(
                    f"[PerplexityService] Search successful",
                    extra={
                        "sources_count": len(sources),
                        "tokens": usage_info["total_tokens"],
                        "attempt": attempt + 1,
                    },
                )

                return {
                    "content": content,
                    "sources": sources,
                    "usage": usage_info,
                }

            except httpx.HTTPStatusError as e:
                logger.error(
                    f"[PerplexityService] HTTP error: {e.response.status_code} - {e.response.text}"
                )
                raise Exception(f"Perplexity API error: {e.response.status_code}")

            except httpx.TimeoutException:
                if attempt < max_retries:
                    # Exponential backoff: 5s, then 10s
                    wait_time = 5 * (2 ** attempt)
                    logger.warning(
                        f"[PerplexityService] Request timeout, retrying in {wait_time}s (attempt {attempt + 1}/{max_retries + 1})"
                    )
                    time.sleep(wait_time)
                    continue
                else:
                    logger.error(f"[PerplexityService] Request timeout after {max_retries + 1} attempts")
                    raise Exception("Perplexity API timeout")

            except Exception as e:
                logger.error(f"[PerplexityService] Unexpected error: {str(e)}", exc_info=True)
                raise
