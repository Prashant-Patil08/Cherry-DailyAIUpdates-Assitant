from config.sources import SOURCE_WEIGHTS

# High-signal keywords that boost item importance
HIGH_SIGNAL_KEYWORDS = [
    "release", "launched", "announced", "open source", "open-source",
    "breakthrough", "state-of-the-art", "SOTA", "benchmark",
    "agentic", "multi-agent", "RAG", "inference", "reasoning",
    "fine-tune", "training", "MCP", "LangGraph", "GPT", "Claude",
    "Gemini", "Llama", "Qwen", "Mistral",
]

LOW_SIGNAL_KEYWORDS = [
    "opinion", "thoughts on", "tutorial", "beginner", "basics",
    "introduction to", "how to learn", "top 10 tips",
]


def score_item(item: dict) -> int:
    """
    Score a news/research item. Higher = more important.
    """
    score = 0

    # Source weight
    source = item.get("source", "")
    score += SOURCE_WEIGHTS.get(source, 2)

    # Keyword boost
    text = (
        item.get("title", "") + " " +
        item.get("summary", "") + " " +
        item.get("description", "")
    ).lower()

    for kw in HIGH_SIGNAL_KEYWORDS:
        if kw.lower() in text:
            score += 2

    for kw in LOW_SIGNAL_KEYWORDS:
        if kw.lower() in text:
            score -= 3

    return max(score, 0)


def rank_items(items: list) -> list:
    """
    Sort items by score descending.
    """
    for item in items:
        item["_score"] = score_item(item)
    return sorted(items, key=lambda x: x["_score"], reverse=True)


def deduplicate(items: list, key: str = "title") -> list:
    """
    Remove near-duplicate items by title.
    """
    seen = set()
    result = []
    for item in items:
        val = item.get(key, "").lower().strip()[:60]
        if val and val not in seen:
            seen.add(val)
            result.append(item)
    return result