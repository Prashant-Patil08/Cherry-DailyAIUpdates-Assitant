# ─────────────────────────────────────────────
#  RSS FEEDS — 15 top AI sources
# ─────────────────────────────────────────────
RSS_FEEDS = [
    # Tier 1 — Labs
    {
        "name": "OpenAI",
        "url": "https://openai.com/blog/rss.xml",
        "weight": 10,
        "tier": 1
    },
    {
        "name": "Anthropic",
        "url": "https://www.anthropic.com/news/rss.xml",
        "weight": 10,
        "tier": 1
    },
    {
        "name": "Google DeepMind",
        "url": "https://deepmind.google/blog/rss/",
        "weight": 10,
        "tier": 1
    },
    {
        "name": "Google AI",
        "url": "https://blog.google/technology/ai/rss/",
        "weight": 10,
        "tier": 1
    },
    {
        "name": "Meta AI",
        "url": "https://ai.meta.com/blog/feed/",
        "weight": 9,
        "tier": 1
    },
    {
        "name": "Microsoft AI",
        "url": "https://blogs.microsoft.com/ai/feed/",
        "weight": 9,
        "tier": 1
    },
    # Tier 2 — Ecosystem
    {
        "name": "Hugging Face",
        "url": "https://huggingface.co/blog/feed.xml",
        "weight": 9,
        "tier": 2
    },
    {
        "name": "NVIDIA AI",
        "url": "https://blogs.nvidia.com/blog/category/deep-learning/feed/",
        "weight": 8,
        "tier": 2
    },
    {
        "name": "AWS ML",
        "url": "https://aws.amazon.com/blogs/machine-learning/feed/",
        "weight": 7,
        "tier": 2
    },
    {
        "name": "LangChain Blog",
        "url": "https://blog.langchain.dev/rss/",
        "weight": 8,
        "tier": 2
    },
    # Tier 3 — Research & Community
    {
        "name": "The Gradient",
        "url": "https://thegradient.pub/rss/",
        "weight": 7,
        "tier": 3
    },
    {
        "name": "Sebastian Raschka",
        "url": "https://magazine.sebastianraschka.com/feed",
        "weight": 7,
        "tier": 3
    },
    {
        "name": "Towards Data Science",
        "url": "https://towardsdatascience.com/feed",
        "weight": 5,
        "tier": 3
    },
    {
        "name": "ArXiv Sanity",
        "url": "http://www.arxiv-sanity.com/rss.xml",
        "weight": 7,
        "tier": 3
    },
    {
        "name": "Import AI",
        "url": "https://importai.substack.com/feed",
        "weight": 8,
        "tier": 3
    },
]

# ─────────────────────────────────────────────
#  FIRECRAWL SEARCH QUERIES
# ─────────────────────────────────────────────
FIRECRAWL_QUERIES = [
    "latest AI news today 2025",
    "new LLM model release this week",
    "agentic AI framework release",
    "latest RAG research development",
    "OpenAI Anthropic Google announcement today",
    "Hugging Face new model trending",
]

# ─────────────────────────────────────────────
#  TAVILY SEARCH QUERIES
# ─────────────────────────────────────────────
TAVILY_QUERIES = [
    "latest AI research breakthroughs this week",
    "new open source LLM model released",
    "agentic AI tools MCP LangGraph update",
    "AI infrastructure inference optimization news",
]

# ─────────────────────────────────────────────
#  ARXIV QUERIES
# ─────────────────────────────────────────────
ARXIV_QUERIES = [
    "agentic AI multi-agent systems",
    "retrieval augmented generation RAG",
    "large language model inference optimization",
    "KV cache efficiency transformer",
]

# ─────────────────────────────────────────────
#  GITHUB SEARCH QUERIES
# ─────────────────────────────────────────────
GITHUB_QUERIES = [
    "agentic ai stars:>200 pushed:>2025-01-01",
    "llm rag framework stars:>100 pushed:>2025-01-01",
    "mcp model context protocol stars:>50",
    "langgraph autogen crewai stars:>100",
]

# ─────────────────────────────────────────────
#  GITHUB REPOS TO MONITOR (for releases/commits)
# ─────────────────────────────────────────────
WATCHED_REPOS = [
    "langchain-ai/langgraph",
    "microsoft/autogen",
    "crewAIInc/crewAI",
    "modelcontextprotocol/python-sdk",
    "openai/openai-python",
    "anthropics/anthropic-sdk-python",
    "huggingface/transformers",
    "huggingface/smolagents",
    "run-llama/llama_index",
    "BerriAI/litellm",
    "browser-use/browser-use",
    "qdrant/qdrant",
]

# ─────────────────────────────────────────────
#  HUGGING FACE
# ─────────────────────────────────────────────
HF_TRENDING_URL = "https://huggingface.co/api/models?sort=trending&limit=20"
HF_SPACES_URL = "https://huggingface.co/api/spaces?sort=trending&limit=10"
HF_DATASETS_URL = "https://huggingface.co/api/datasets?sort=trending&limit=10"

# ─────────────────────────────────────────────
#  SOURCE WEIGHT TABLE (for scoring)
# ─────────────────────────────────────────────
SOURCE_WEIGHTS = {
    "OpenAI": 10,
    "Anthropic": 10,
    "Google DeepMind": 10,
    "Google AI": 10,
    "Meta AI": 9,
    "Microsoft AI": 9,
    "NVIDIA": 9,
    "Hugging Face": 9,
    "LangChain Blog": 8,
    "Import AI": 8,
    "Sebastian Raschka": 7,
    "The Gradient": 7,
    "AWS ML": 7,
    "ArXiv Sanity": 7,
    "Towards Data Science": 5,
    "Firecrawl": 6,
    "Tavily": 6,
    "GitHub": 7,
    "ArXiv": 8,
}