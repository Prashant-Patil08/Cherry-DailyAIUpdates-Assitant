import feedparser
from config.sources import RSS_FEEDS
from config.settings import MAX_NEWS_PER_FEED


def get_rss_news() -> list:
    """
    Fetch news from all RSS feeds. Returns ranked by source weight.
    """
    all_items = []

    for feed_conf in RSS_FEEDS:
        try:
            feed = feedparser.parse(feed_conf["url"])
            for entry in feed.entries[:MAX_NEWS_PER_FEED]:
                all_items.append({
                    "title": entry.get("title", ""),
                    "url": entry.get("link", ""),
                    "summary": entry.get("summary", "")[:300],
                    "source": feed_conf["name"],
                    "weight": feed_conf["weight"],
                    "tier": feed_conf["tier"],
                })
        except Exception as e:
            print(f"[RSS] {feed_conf['name']} error: {e}")

    # Sort by source weight
    all_items.sort(key=lambda x: x["weight"], reverse=True)
    return all_items