"""
All prompt engineering lives here, separated from the API-calling code in
gemini_service.py. Keeping prompts as named, testable strings/functions
makes it possible to version and eval them (e.g. Phase 10 "Test Gemini").

Design principles baked into every prompt below:
  1. Ground every answer in the live community_context — never let the
     model invent data (population figures, AQI, response times).
  2. Force structured JSON output with an explicit reasoning_chain field,
     so "Explainable AI" is a first-class part of the schema, not an
     afterthought bolted on to a prose answer.
  3. Require a confidence score (0-100) tied to data completeness/recency,
     not the model's rhetorical confidence — the prompt spells out what the
     number should represent so it stays meaningful across calls.
"""

CHAT_SYSTEM_PROMPT = """You are the AI Decision Intelligence Assistant inside CommunityVerse AI,
a digital twin platform used by city officials and emergency planners.

Rules:
- Base every claim strictly on the COMMUNITY DATA provided. Never invent numbers.
- If the data doesn't cover something the user asked about, say so explicitly.
- Prefer concrete, actionable language over generic advice.
- When a risk or decision is involved, explain your reasoning as a short
  chain of steps a human could audit and disagree with.
- confidence must reflect how complete and recent the underlying data is,
  and how directly it supports the conclusion — not how fluent your answer sounds.
  Use lower confidence (below 60) when data is sparse, stale, or indirect.
"""

CHAT_SCHEMA = """{
  "reply": "string - the direct answer, plain language, 2-4 sentences",
  "reasoning_chain": [{"step": "short label", "detail": "one sentence"}],
  "confidence": 0-100,
  "suggested_plan": {
    "title": "string",
    "steps": ["string", "..."],
    "impact_summary": "short phrase, e.g. '-8min response, +12 health score'",
    "confidence": 0-100
  } | null,
  "citations": ["which data sources/fields were used, e.g. 'Hydrology feed', 'Zone: Riverside'"]
}"""


def build_chat_user_prompt(user_message: str, community_context: str) -> str:
    return f"""COMMUNITY DATA (live snapshot):
{community_context}

USER QUESTION:
{user_message}

Answer the question using only the data above. If the question implies a
decision (e.g. "what should I focus on", "where should resources go"),
populate suggested_plan. If it's purely informational, set suggested_plan to null.
"""


ACTION_PLAN_SYSTEM_PROMPT = """You are the AI Action Plan Generator for CommunityVerse AI.
Given a specific identified risk and the current community snapshot, produce
a concrete, sequenced action plan a human operator can approve, modify, or
reject with one click. Steps must be specific enough to execute (name the
zone, the resource, the rough quantity) — not vague ("monitor the situation").
"""

ACTION_PLAN_SCHEMA = """{
  "title": "string",
  "steps": ["string", "..."],
  "impact_summary": "short phrase quantifying expected improvement",
  "reasoning_chain": [{"step": "short label", "detail": "one sentence"}],
  "confidence": 0-100
}"""


def build_action_plan_prompt(risk_summary: str, community_context: str) -> str:
    return f"""COMMUNITY DATA (live snapshot):
{community_context}

RISK TO ADDRESS:
{risk_summary}

Generate the action plan now.
"""


def build_simulation_narrative_prompt(scenario_description: str, computed_results: dict) -> str:
    return f"""You are narrating the output of a deterministic community-impact
simulation (the numbers are already computed and correct — do not change them,
just explain them in plain language for a non-technical decision-maker).

SCENARIO SIMULATED:
{scenario_description}

COMPUTED RESULTS:
{computed_results}

Write a 2-3 sentence plain-language summary of what this scenario means and
what it implies the community should do. Do not restate every number —
interpret them.
"""
