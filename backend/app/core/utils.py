import json
from app.core.logging import logger

def parse_json_from_response(response_text: str, agent_name: str) -> any:
    """
    Parse JSON from a Claude response, handling markdown code blocks.
    """
    try:
        # Extract JSON from response (handle cases where Claude adds text before/after)
        if "```json" in response_text:
            # Extract from code block
            json_start = response_text.find("```json") + 7
            json_end = response_text.find("```", json_start)
            response_text = response_text[json_start:json_end].strip()
        elif "```" in response_text:
            # Extract from code block without language specifier
            json_start = response_text.find("```") + 3
            json_end = response_text.find("```", json_start)
            response_text = response_text[json_start:json_end].strip()

        return json.loads(response_text)
    except json.JSONDecodeError:
        logger.warning(f"[{agent_name}] Failed to parse response as JSON")
        return None
