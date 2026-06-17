from pathlib import Path

from agent.hermes_agent import (
    run_agent
)

def deep_research(
    topic,
    context
):

    prompt = (
        Path(
            "prompts/deep_research.md"
        )
        .read_text(
            encoding="utf-8"
        )
    )

    final_prompt = f"""
{prompt}

TOPIC:

{topic}

CONTEXT:

{context}
"""

    return run_agent(
        final_prompt
    )