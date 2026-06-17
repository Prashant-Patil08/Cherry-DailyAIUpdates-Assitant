"""
Cherry AI Research Intelligence Platform
RSS collector — fetches from RSS/Atom feeds.

Handles: OpenAI, Anthropic, Google DeepMind, Hugging Face blog, etc.
"""

import feedparser
from datetime import datetime
from typing import List, Optional

from app.collectors.base import RawItem
from app.config.scoring import SOURCE_TIERS


# Feed configuration: (source_name, url)
RSS_FEEDS = [
    ("openai_blog", "https://openai.com/blog/rss.xml"),
    ("anthropic_news", "https://www.anthropic.com/news/rss.xml"),
    ("google_deepmind", "https://deepmind.google/blog/rss/"),
    ("google_ai", "https://blog.google/technology/ai/rss/"),
    ("meta_ai", "https://ai.meta.com/blog/feed/"),
    ("microsoft_ai", "https://blogs.microsoft.com/ai/feed/"),
    ("huggingface_blog", "https://huggingface.co/blog/feed.xml"),
    ("langchain_blog", "https://blog.langchain.dev/rss/"),
    ("nvidia_ai", "https://blogs.nvidia.com/blog/category/deep-learning/feed/"),
    ("aws_ml", "https://aws.amazon.com/blogs/machine-learning/feed/"),
    ("the_gradient", "https://thegradient.pub/rss/"),
    ("sebastian_raschka", "https://magazine.sebastianraschka.com/feed"),
    ("towards_data_science", "https://towardsdatascience.com/feed"),
    ("import_ai", "https://importai.substack.com/feed"),
]


def canonicalize_url(url: str) -> str:
    """
    Normalize URL for deduplication.
    - Force https
    - Strip utm_* parameters
    - Strip trailing slash
    - Lowercase domain
    """
    from urllib.parse import urlparse, parse_qs, urlencode, urlunparse
    
    parsed = urlparse(url)
    
    # Force https
    scheme = "https" if parsed.scheme in ("http", "https") else parsed.scheme
    
    # Lowercase domain
    netloc = parsed.netloc.lower()
    
    # Strip utm_* params
    query_params = parse_qs(parsed.query)
    filtered_params = {k: v for k, v in query_params.items() if not k.startswith("utm_")}
    query = urlencode(filtered_params, doseq=True) if filtered_params else ""
    
    # Strip trailing slash from path
    path = parsed.path.rstrip("/") or "/"
    
    return urlunparse((scheme, netloc, path, parsed.params, query, parsed.fragment))


def parse_published_date(date_str: str) -> Optional[datetime]:
    """Parse RSS pubDate string to datetime."""
    if not date_str:
        return None
    
    try:
        # Try common RSS date formats
        for fmt in [
            "%a, %d %b %Y %H:%M:%S %Z",
            "%a, %d %b %Y %H:%M:%S %z",
            "%Y-%m-%dT%H:%M:%S%z",
            "%Y-%m-%dT%H:%M:%SZ",
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d",
        ]:
            try:
                return datetime.strptime(date_str, fmt)
            except ValueError:
                continue
        
        # Fallback: use feedparser's parsed tuple
        import time
        parsed = feedparser._parse_date(date_str)
        if parsed:
            return datetime(*parsed[:6])
    except Exception:
        pass
    
    return None


def collect_rss_feeds(max_per_feed: int = 10) -> List[RawItem]:
    """
    Collect items from all configured RSS feeds.
    
    Args:
        max_per_feed: Maximum items to fetch per feed
    
    Returns:
        List of RawItem objects
    """
    results = []
    
    for source_name, url in RSS_FEEDS:
        tier = SOURCE_TIERS.get(source_name, 2)
        
        try:
            feed = feedparser.parse(url)
            
            for entry in feed.entries[:max_per_feed]:
                title = entry.get("title", "")
                link = entry.get("link", "")
                
                if not title or not link:
                    continue
                
                summary = entry.get("summary", "") or entry.get("description", "")
                author = entry.get("author", "")
                published = entry.get("published", "")
                
                item = RawItem(
                    source_name=source_name,
                    source_tier=tier,
                    title=title.strip(),
                    url=link,
                    canonical_url=canonicalize_url(link),
                    summary=summary[:500] if summary else None,
                    author=author or None,
                    published_at=parse_published_date(published),
                    category_hint="breaking_news",  # RSS is typically news
                    raw_payload={
                        "feed_entries": len(feed.entries),
                        "feed_title": feed.feed.get("title", ""),
                    },
                )
                results.append(item)
            
            print(f"[RSS] {source_name}: fetched {min(len(feed.entries), max_per_feed)} items")
            
        except Exception as e:
            print(f"[RSS] {source_name} error: {e}")
            # Record failure in DB (will be handled by caller)
    
    return results


if __name__ == "__main__":
    # Test run
    items = collect_rss_feeds(max_per_feed=3)
    print(f"\nCollected {len(items)} items from RSS feeds")
    for item in items[:5]:
        print(f"  - [{item.source_tier}] {item.title[:60]}...")
