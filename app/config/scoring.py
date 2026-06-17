"""
Source tier configuration — credibility tiers for scoring.

Tier 1: Official sources (labs, official blogs)
Tier 2: Aggregator/community signal
Tier 3: Broad web discovery, needs heavier filtering
"""

# Source name -> tier mapping
SOURCE_TIERS = {
    # Tier 1 — Official
    "openai_blog": 1,
    "anthropic_news": 1,
    "google_deepmind": 1,
    "google_ai": 1,
    "meta_ai": 1,
    "microsoft_ai": 1,
    "huggingface_blog": 1,
    "arxiv": 1,
    "github_releases": 1,
    
    # Tier 2 — Aggregator/Community
    "hackernews": 2,
    "huggingface_trending": 2,
    "github_trending": 2,
    "marktechpost": 2,
    "the_gradient": 2,
    "sebastian_raschka": 2,
    "simon_willison": 2,
    "langchain_blog": 2,
    "nvidia_ai": 2,
    "aws_ml": 2,
    
    # Tier 3 — Broad discovery
    "tavily": 3,
    "firecrawl": 3,
    "towards_data_science": 3,
    "arxiv_sanity": 3,
    "import_ai": 3,
}

# Tier scores for credibility calculation
TIER_SCORES = {
    1: 1.0,
    2: 0.7,
    3: 0.4,
}

# Category half-life in hours (for freshness decay)
CATEGORY_HALF_LIFE = {
    "breaking_news": 6,      # News decays fast
    "model_release": 24,
    "github_repo": 24,
    "research_paper": 72,    # Papers stay relevant longer
    "infrastructure": 48,
    "benchmark": 48,
    "agentic_ai": 24,
    "rag": 24,
    "mcp": 24,
}

# Default scoring weights
DEFAULT_WEIGHTS = {
    "credibility": 0.25,
    "relevance": 0.30,
    "freshness": 0.20,
    "impact": 0.25,
}

# Category-specific weight overrides
CATEGORY_WEIGHTS = {
    "breaking_news": {
        "credibility": 0.20,
        "relevance": 0.25,
        "freshness": 0.35,   # Freshness matters most
        "impact": 0.20,
    },
    "research_paper": {
        "credibility": 0.30,
        "relevance": 0.40,   # Relevance matters most
        "freshness": 0.10,
        "impact": 0.20,
    },
}
