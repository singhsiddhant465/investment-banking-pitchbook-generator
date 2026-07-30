"""
llm_writer.py
Generates the written sections of the pitchbook (company overview, industry
overview, SWOT, competitor analysis) using an LLM, grounded in the real
financial data pulled by data_fetcher.py. Supports OpenAI or Anthropic —
set PITCHBOOK_LLM_PROVIDER=openai|anthropic as an environment variable.
"""

from __future__ import annotations
import json
from typing import Any

import config


def _call_llm(system_prompt: str, user_prompt: str) -> str:
    """Routes to whichever provider is configured. Both paths are lazy-imported
    so you only need the SDK for the provider you actually use installed."""
    if config.LLM_PROVIDER == "anthropic":
        return _call_anthropic(system_prompt, user_prompt)
    return _call_openai(system_prompt, user_prompt)


def _call_openai(system_prompt: str, user_prompt: str) -> str:
    from openai import OpenAI
    client = OpenAI(api_key=config.OPENAI_API_KEY)
    resp = client.chat.completions.create(
        model=config.OPENAI_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.4,
    )
    return resp.choices[0].message.content.strip()


def _call_anthropic(system_prompt: str, user_prompt: str) -> str:
    import anthropic
    client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
    resp = client.messages.create(
        model=config.ANTHROPIC_MODEL,
        max_tokens=800,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
    )
    return resp.content[0].text.strip()


SYSTEM_PROMPT = (
    "You are a financial research analyst writing concise, factual sections "
    "for an internal investment-banking pitchbook. Write in plain, professional "
    "prose with no markdown formatting, no headers, and no bullet points unless "
    "explicitly asked for a list. Base every claim only on the data given to you "
    "— never invent specific figures. If data is missing, write around it "
    "gracefully instead of guessing a number."
)


def generate_company_overview(profile: dict[str, Any]) -> str:
    prompt = f"""
Write a 4-6 sentence company overview for a pitchbook, based on this data:

Company: {profile['name']} ({profile['ticker']})
Sector: {profile['sector']}
Industry: {profile['industry']}
Employees: {profile['employees']}
Market Cap: {profile.get('market_cap')}
Business description (source material, do not copy verbatim, paraphrase and condense): {profile['description'][:1200]}
"""
    return _call_llm(SYSTEM_PROMPT, prompt)


def generate_industry_overview(profile: dict[str, Any]) -> str:
    prompt = f"""
Write a 4-5 sentence overview of the industry landscape for a pitchbook on
{profile['name']}, which operates in the {profile['industry']} industry
within the {profile['sector']} sector. Cover general industry dynamics,
typical competitive pressures, and growth drivers relevant to this space.
Do not invent specific statistics; speak in general, defensible terms.
"""
    return _call_llm(SYSTEM_PROMPT, prompt)


def generate_swot(profile: dict[str, Any], financials: dict[str, Any]) -> dict[str, list[str]]:
    ratios = financials.get("ratios", {})
    prompt = f"""
Based on the data below, produce a SWOT analysis for {profile['name']}.
Return ONLY valid JSON with this exact shape, no other text:
{{"strengths": ["...", "..."], "weaknesses": ["...", "..."], "opportunities": ["...", "..."], "threats": ["...", "..."]}}
Give exactly 3 bullet points per category, each one sentence.

Company: {profile['name']}
Sector: {profile['sector']} | Industry: {profile['industry']}
Profit margin: {ratios.get('profit_margin')}
Operating margin: {ratios.get('operating_margin')}
Return on equity: {ratios.get('return_on_equity')}
Debt to equity: {ratios.get('debt_to_equity')}
Revenue trend (most recent first): {financials.get('revenue')}
"""
    raw = _call_llm(SYSTEM_PROMPT, prompt)
    try:
        # Strip accidental code fences if the model adds them
        cleaned = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Fail gracefully rather than crashing the whole pipeline
        return {
            "strengths": ["Could not parse LLM output."],
            "weaknesses": [], "opportunities": [], "threats": [],
        }


def generate_competitor_analysis(profile: dict[str, Any]) -> str:
    prompt = f"""
Write a short (4-5 sentence) competitor analysis for {profile['name']},
which operates in the {profile['industry']} industry within {profile['sector']}.
Name 2-3 plausible, well-known competitors in this space based on general
knowledge of the industry, and briefly contrast their positioning. Be clear
that this is a general competitive landscape view, not verified real-time data.
"""
    return _call_llm(SYSTEM_PROMPT, prompt)
