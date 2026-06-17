from tavily import TavilyClient
from config.settings import TAVILY_API_KEY, MAX_TAVILY_QUERIES
from config.sources import TAVILY_QUERIES


def get_tavily_news() -> list:
    """
    Search for AI news using Tavily across multiple queries.
    Tavily is better at real-time web search than Firecrawl.
    """
    if not TAVILY_API_KEY:
        print("[Tavily] No API key. Skipping.")
        return []

    client = TavilyClient(api_key=TAVILY_API_KEY)
    results = []

    for query in TAVILY_QUERIES[:MAX_TAVILY_QUERIES]:
        try:
            response = client.search(
                query=query,
                search_depth="advanced",
                max_results=5,
                include_answer=False,
            )
            for item in response.get("results", []):
                results.append({
                    "title": item.get("title", ""),
                    "url": item.get("url", ""),
                    "snippet": item.get("content", "")[:300],
                    "source": "Tavily",
                    "score": item.get("score", 0),
                    "query": query,
                })
        except Exception as e:
            print(f"[Tavily] Query '{query}' error: {e}")

    # Sort by relevance score
    results.sort(key=lambda x: x.get("score", 0), reverse=True)
    return results