"""
Thin wrapper around the Gemini API. Nothing else in the codebase should
import google.generativeai directly — routing everything through this one
module means:
  1. Swapping models/providers later touches one file.
  2. We can enforce a single structured-output contract everywhere.
  3. Prompt templates live in one place (prompts.py) and are easy to eval.

Requires GEMINI_API_KEY in the environment (see .env.example). Get a key at
https://aistudio.google.com/apikey
"""
import json
import logging

import google.generativeai as genai

from app.core.config import settings
from app.services import prompts

logger = logging.getLogger("gemini_service")

_configured = False


def _ensure_configured():
    global _configured
    if not _configured:
        if not settings.gemini_api_key:
            raise RuntimeError(
                "GEMINI_API_KEY is not set. Add it to your .env file — "
                "see .env.example. Get a key at https://aistudio.google.com/apikey"
            )
        genai.configure(api_key=settings.gemini_api_key)
        _configured = True


def _model():
    _ensure_configured()
    return genai.GenerativeModel(settings.gemini_model)


async def generate_structured(system_prompt: str, user_prompt: str, schema_hint: str) -> dict:
    """Calls Gemini and parses a JSON object out of the response.

    `schema_hint` is a short description of the exact JSON shape we require —
    it gets appended to the prompt. Gemini's JSON mode (response_mime_type)
    is used so we don't have to strip markdown fences ourselves.
    """
    model = _model()
    full_prompt = f"{system_prompt}\n\n{user_prompt}\n\nRespond ONLY with JSON matching this shape:\n{schema_hint}"

    response = await model.generate_content_async(
        full_prompt,
        generation_config={"response_mime_type": "application/json", "temperature": 0.3},
    )
    try:
        return json.loads(response.text)
    except (json.JSONDecodeError, AttributeError) as e:
        logger.error("Gemini returned non-JSON output: %s", response.text if response else e)
        raise RuntimeError("AI response could not be parsed") from e


async def chat_reply(user_message: str, community_context: str) -> dict:
    """Main entry point for the AI Chat Assistant. Returns the structured
    reasoning/answer/confidence/plan payload defined in prompts.CHAT_SCHEMA."""
    return await generate_structured(
        system_prompt=prompts.CHAT_SYSTEM_PROMPT,
        user_prompt=prompts.build_chat_user_prompt(user_message, community_context),
        schema_hint=prompts.CHAT_SCHEMA,
    )


async def narrate_simulation(scenario_description: str, computed_results: dict) -> str:
    """Turns the deterministic simulation numbers into a short plain-language
    explanation. The numbers themselves come from simulation_engine.py —
    Gemini only explains them, it never invents them."""
    model = _model()
    prompt = prompts.build_simulation_narrative_prompt(scenario_description, computed_results)
    response = await model.generate_content_async(prompt, generation_config={"temperature": 0.4})
    return response.text.strip()


async def generate_action_plan(risk_summary: str, community_context: str) -> dict:
    """Generates a structured, explainable action plan for a specific risk."""
    return await generate_structured(
        system_prompt=prompts.ACTION_PLAN_SYSTEM_PROMPT,
        user_prompt=prompts.build_action_plan_prompt(risk_summary, community_context),
        schema_hint=prompts.ACTION_PLAN_SCHEMA,
    )
