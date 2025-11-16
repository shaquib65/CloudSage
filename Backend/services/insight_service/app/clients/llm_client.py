"""LLM client for generating insights using Gemini API."""

import json
from typing import Any

import httpx

from shared.models.events import AnomalyEvent

from ..core.config import get_settings
from shared.utils.logging import get_logger

logger = get_logger(__name__)


def _build_prompt(anomaly: AnomalyEvent, context: dict[str, Any] | None = None) -> str:
    """
    Build a prompt for the LLM based on the anomaly.

    Args:
        anomaly: AnomalyEvent to generate insight for
        context: Additional context dictionary

    Returns:
        Prompt string
    """
    prompt = f"""CloudSage is an intelligent monitoring and anomaly detection platform for E-commerce and Stock Broker APIs.

An anomaly has been detected with the following details:

- Service: {anomaly.service_name}
- Endpoint: {anomaly.endpoint}
- Environment: {anomaly.environment}
- Metric Type: {anomaly.metric_type}
- Observed Value: {anomaly.observed_value} {anomaly.units}
- Expected Value: {anomaly.expected_value} {anomaly.units}
- Anomaly Score (z-score): {anomaly.anomaly_score:.2f}
- Severity: {anomaly.severity.value}
- Algorithm: {anomaly.algorithm}

Please provide:
1. A concise summary (1-3 sentences) explaining what this anomaly indicates.
2. A list of 2-5 possible root causes for this anomaly.
3. A list of 2-5 recommended actions to address or investigate this anomaly.

Format your response as JSON with the following structure:
{{
  "summary": "Your summary here",
  "root_cause_hypothesis": ["cause1", "cause2", ...],
  "recommended_actions": ["action1", "action2", ...]
}}
"""

    if context:
        prompt += f"\nAdditional context: {json.dumps(context, indent=2)}"

    return prompt


async def generate_insight(
    anomaly: AnomalyEvent, context: dict[str, Any] | None = None
) -> dict[str, Any]:
    """
    Generate an insight for an anomaly using the LLM.

    Args:
        anomaly: AnomalyEvent to generate insight for
        context: Additional context dictionary

    Returns:
        Dictionary with insight data (summary, root_cause_hypothesis, recommended_actions, etc.)
    """
    settings = get_settings()

    if not settings.gemini_api_key:
        logger.warning("GEMINI_API_KEY not configured, returning fallback insight")
        return {
            "summary": "LLM is not configured; this is a fallback summary. Please configure GEMINI_API_KEY to generate insights.",
            "root_cause_hypothesis": [
                "LLM service not configured",
                "Unable to analyze anomaly without LLM",
            ],
            "recommended_actions": [
                "Configure GEMINI_API_KEY environment variable",
                "Review anomaly metrics manually",
            ],
            "llm_model": settings.gemini_model_name,
            "prompt_version": "v1",
            "raw_context": context or {},
        }

    try:
        prompt = _build_prompt(anomaly, context)

        # Construct Gemini API URL
        url = f"{settings.gemini_api_base_url}/models/{settings.gemini_model_name}:generateContent"
        params = {"key": settings.gemini_api_key}

        payload = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": prompt,
                        }
                    ]
                }
            ],
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, params=params, json=payload)
            response.raise_for_status()

            data = response.json()

            # Extract generated text from Gemini response
            # The structure is typically: data['candidates'][0]['content']['parts'][0]['text']
            generated_text = ""
            if "candidates" in data and len(data["candidates"]) > 0:
                candidate = data["candidates"][0]
                if "content" in candidate and "parts" in candidate["content"]:
                    parts = candidate["content"]["parts"]
                    if len(parts) > 0 and "text" in parts[0]:
                        generated_text = parts[0]["text"]

            if not generated_text:
                logger.warning("No text generated from Gemini API")
                raise ValueError("No text generated from Gemini API")

            # Try to parse as JSON
            try:
                # Extract JSON from the response (might be wrapped in markdown code blocks)
                json_start = generated_text.find("{")
                json_end = generated_text.rfind("}") + 1
                if json_start >= 0 and json_end > json_start:
                    json_text = generated_text[json_start:json_end]
                    parsed = json.loads(json_text)
                else:
                    parsed = json.loads(generated_text)
            except json.JSONDecodeError:
                # If JSON parsing fails, try to extract structured data from text
                logger.warning("Failed to parse Gemini response as JSON, using fallback parsing")
                lines = generated_text.split("\n")
                summary = ""
                root_causes = []
                actions = []

                current_section = None
                for line in lines:
                    line = line.strip()
                    if not line:
                        continue
                    if "summary" in line.lower() or "1." in line:
                        current_section = "summary"
                        summary = line.replace("1.", "").replace("Summary:", "").strip()
                    elif "root cause" in line.lower() or "2." in line:
                        current_section = "root_cause"
                    elif "recommended" in line.lower() or "3." in line:
                        current_section = "actions"
                    elif line.startswith("-") or line.startswith("*"):
                        item = line[1:].strip()
                        if current_section == "root_cause":
                            root_causes.append(item)
                        elif current_section == "actions":
                            actions.append(item)

                parsed = {
                    "summary": summary or generated_text[:200],
                    "root_cause_hypothesis": root_causes or ["Unable to parse root causes"],
                    "recommended_actions": actions or ["Review anomaly manually"],
                }

            return {
                "summary": parsed.get("summary", generated_text[:200]),
                "root_cause_hypothesis": parsed.get("root_cause_hypothesis", []),
                "recommended_actions": parsed.get("recommended_actions", []),
                "llm_model": settings.gemini_model_name,
                "prompt_version": "v1",
                "raw_context": context or {},
            }

    except Exception as e:
        logger.error(f"Error generating insight from LLM: {e}", exc_info=True)
        # Return fallback insight on error
        return {
            "summary": f"Error generating insight: {str(e)}. Please review the anomaly manually.",
            "root_cause_hypothesis": ["LLM service error", "Unable to analyze anomaly"],
            "recommended_actions": [
                "Review anomaly metrics manually",
                "Check LLM service configuration",
            ],
            "llm_model": settings.gemini_model_name,
            "prompt_version": "v1",
            "raw_context": context or {},
        }

