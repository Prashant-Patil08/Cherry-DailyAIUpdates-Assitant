import json
from pathlib import Path
from agent.gemini_client import generate_structured

SOUL_PATH = Path("SOUL.md")


def load_soul() -> str:
    if SOUL_PATH.exists():
        return SOUL_PATH.read_text(encoding="utf-8")
    return "You are Cherry, an AI Research Analyst."


def run_agent(
    prompt_template: str,
    data_payload: dict,
    change_summary: str = "",
) -> str:
    """
    Main agent entrypoint.

    Args:
        prompt_template: The prompt from prompts/*.md
        data_payload: Structured dict with news/github/models/papers
        change_summary: What changed since yesterday
    """
    soul = load_soul()

    # Serialize data cleanly so Gemini doesn't confuse categories
    structured_data = json.dumps(data_payload, indent=2, ensure_ascii=False)

    final_prompt = f"""
{soul}

---

INSTRUCTIONS:
{prompt_template}

---

CHANGE INTELLIGENCE (what changed since yesterday):
{change_summary if change_summary else "First run — no previous data available."}

---

RESEARCH DATA (use ONLY this data, do not invent):
{structured_data}

---

Generate the digest now. Be specific. Be technical. Be accurate.
Every section must reference actual items from the RESEARCH DATA above.
Do not generalize. Do not summarize broadly. Cite specifics.
"""

    return generate_structured(final_prompt)