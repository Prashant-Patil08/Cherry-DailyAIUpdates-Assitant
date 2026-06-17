"""Cherry collectors package."""
from app.collectors.base import RawItem
from app.collectors.rss_collector import collect_rss_feeds

__all__ = ["RawItem", "collect_rss_feeds"]
