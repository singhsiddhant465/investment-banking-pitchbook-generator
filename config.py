"""
config.py
Central place for settings, read from environment variables (or a .env file
if you use python-dotenv). Keeps API keys out of source code.
"""

import os

# Which LLM to use for the written sections: "openai" or "anthropic"
LLM_PROVIDER = os.getenv("PITCHBOOK_LLM_PROVIDER", "openai").lower()

# API keys — set these as real environment variables, never hardcode them.
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

# Models
OPENAI_MODEL = os.getenv("PITCHBOOK_OPENAI_MODEL", "gpt-4o-mini")
ANTHROPIC_MODEL = os.getenv("PITCHBOOK_ANTHROPIC_MODEL", "claude-sonnet-4-5")

# How many years of financial history to show in trends
FINANCIAL_HISTORY_YEARS = 4

# Output paths
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")
CHARTS_DIR = os.path.join(OUTPUT_DIR, "charts")


def validate_config():
    """Raise a clear error early if the chosen provider has no key set."""
    if LLM_PROVIDER == "openai" and not OPENAI_API_KEY:
        raise EnvironmentError(
            "PITCHBOOK_LLM_PROVIDER is 'openai' but OPENAI_API_KEY is not set. "
            "Set it with: export OPENAI_API_KEY=sk-..."
        )
    if LLM_PROVIDER == "anthropic" and not ANTHROPIC_API_KEY:
        raise EnvironmentError(
            "PITCHBOOK_LLM_PROVIDER is 'anthropic' but ANTHROPIC_API_KEY is not set. "
            "Set it with: export ANTHROPIC_API_KEY=sk-ant-..."
        )
