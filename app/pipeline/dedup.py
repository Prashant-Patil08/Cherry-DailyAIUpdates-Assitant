"""
Cherry AI Research Intelligence Platform
Pipeline: Normalization and Deduplication.

Normalizes RawItem objects and performs:
- Exact dedup (canonical URL hash)
- Near-duplicate merge (title embedding similarity)
- Multi-source corroboration tracking
"""

import hashlib
from typing import List, Dict, Any
from datetime import datetime, timedelta

from app.collectors.base import RawItem


def compute_canonical_hash(canonical_url: str) -> str:
    """Compute a stable hash for a canonical URL."""
    return hashlib.sha256(canonical_url.encode()).hexdigest()[:16]


def normalize_items(items: List[RawItem]) -> List[Dict[str, Any]]:
    """
    Convert RawItem objects to normalized dicts for DB storage.
    
    Returns list of dicts ready for save_item().
    """
    normalized = []
    
    for item in items:
        # Filter out items with no canonical URL
        if not item.canonical_url:
            print(f"[Normalize] Dropping item with no URL: {item.title[:50]}")
            continue
        
        # Filter out old items (outside lookback window)
        # Default 48h for daily runs
        if item.published_at:
            age_hours = (datetime.now() - item.published_at).total_seconds() / 3600
            if age_hours > 48:
                continue
        
        normalized.append({
            "source_name": item.source_name,
            "source_tier": item.source_tier,
            "title": item.title,
            "url": item.url,
            "canonical_url": item.canonical_url,
            "summary": item.summary,
            "full_text": item.full_text,
            "author": item.author,
            "published_at": item.published_at,
            "metrics": item.metrics,
            "also_covered_by": item.also_covered_by,
            "raw_payload": item.raw_payload,
            "primary_category": item.category_hint,  # Will be refined by classifier
            "tags": [],
        })
    
    return normalized


def exact_dedup(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Remove exact duplicates by canonical URL.
    
    When multiple sources cover the same story (same URL),
    keep the highest-tier source and track others in also_covered_by.
    """
    seen: Dict[str, Dict[str, Any]] = {}
    
    for item in items:
        url_hash = compute_canonical_hash(item["canonical_url"])
        
        if url_hash not in seen:
            seen[url_hash] = item.copy()
            seen[url_hash]["_url_hash"] = url_hash
        else:
            # Duplicate found — merge
            existing = seen[url_hash]
            
            # Keep higher tier source as primary
            if item["source_tier"] < existing["source_tier"]:
                # New item has better tier, swap
                existing["also_covered_by"].append(existing["source_name"])
                existing["source_name"] = item["source_name"]
                existing["source_tier"] = item["source_tier"]
                existing["url"] = item["url"]
            else:
                existing["also_covered_by"].append(item["source_name"])
            
            # Merge metrics from both sources
            for key, value in item.get("metrics", {}).items():
                if key not in existing.get("metrics", {}):
                    existing.setdefault("metrics", {})[key] = value
    
    # Clean up internal fields
    result = []
    for item in seen.values():
        item.pop("_url_hash", None)
        result.append(item)
    
    return result


def near_duplicate_merge(
    items: List[Dict[str, Any]],
    title_threshold: float = 0.85,
    time_window_hours: int = 6
) -> List[Dict[str, Any]]:
    """
    Merge near-duplicates based on title similarity within time window.
    
    This handles cases where different outlets cover the same story
    with different URLs but very similar titles.
    
    Note: Full implementation would use embeddings here.
    For now, uses simple string similarity as placeholder.
    """
    # Placeholder: simple title prefix matching
    # Real implementation would use sentence-transformers or Gemini embeddings
    
    def title_similarity(t1: str, t2: str) -> float:
        """Simple Jaccard similarity on word sets."""
        words1 = set(t1.lower().split())
        words2 = set(t2.lower().split())
        if not words1 or not words2:
            return 0.0
        intersection = len(words1 & words2)
        union = len(words1 | words2)
        return intersection / union if union > 0 else 0.0
    
    merged = []
    used = set()
    
    for i, item in enumerate(items):
        if i in used:
            continue
        
        # Find similar items
        similar = [i]
        for j, other in enumerate(items):
            if j <= i or j in used:
                continue
            
            # Check time proximity
            if item.get("published_at") and other.get("published_at"):
                time_diff = abs(
                    (item["published_at"] - other["published_at"]).total_seconds() / 3600
                )
                if time_diff > time_window_hours:
                    continue
            
            # Check title similarity
            sim = title_similarity(item["title"], other["title"])
            if sim >= title_threshold:
                similar.append(j)
        
        # Merge similar items
        if len(similar) > 1:
            primary = items[similar[0]].copy()
            for idx in similar[1:]:
                dup = items[idx]
                if dup["source_name"] not in primary["also_covered_by"]:
                    primary["also_covered_by"].append(dup["source_name"])
                used.add(idx)
            merged.append(primary)
        else:
            merged.append(item)
        
        used.add(i)
    
    return merged


def filter_low_quality(items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Filter out low-quality items:
    - No summary and no full_text (ghost items)
    - Title too short (< 10 chars)
    - Domain on blocklist
    """
    BLOCKLIST_DOMAINS = {
        "contently.com",
        "taboola.com",
        "outbrain.com",
        "adsrvr.org",
    }
    
    filtered = []
    for item in items:
        # Check title length
        if len(item.get("title", "")) < 10:
            continue
        
        # Check for content
        if not item.get("summary") and not item.get("full_text"):
            continue
        
        # Check domain blocklist
        from urllib.parse import urlparse
        domain = urlparse(item.get("canonical_url", "")).netloc.lower()
        if any(blocked in domain for blocked in BLOCKLIST_DOMAINS):
            continue
        
        filtered.append(item)
    
    return filtered


def deduplicate_and_filter(items: List[RawItem]) -> List[Dict[str, Any]]:
    """
    Full deduplication pipeline.
    
    Args:
        items: List of RawItem from collectors
    
    Returns:
        List of normalized, deduplicated item dicts
    """
    print(f"[Dedup] Starting with {len(items)} raw items")
    
    # Step 1: Normalize
    normalized = normalize_items(items)
    print(f"[Dedup] After normalization: {len(normalized)} items")
    
    # Step 2: Exact dedup by URL
    exact_deduped = exact_dedup(normalized)
    print(f"[Dedup] After exact dedup: {len(exact_deduped)} items")
    
    # Step 3: Near-duplicate merge
    near_deduped = near_duplicate_merge(exact_deduped)
    print(f"[Dedup] After near-dedup: {len(near_deduped)} items")
    
    # Step 4: Filter low quality
    filtered = filter_low_quality(near_deduped)
    print(f"[Dedup] After quality filter: {len(filtered)} items")
    
    return filtered


if __name__ == "__main__":
    # Test with sample data
    from app.collectors.rss_collector import collect_rss_feeds
    
    raw_items = collect_rss_feeds(max_per_feed=5)
    print(f"\nCollected {len(raw_items)} raw items")
    
    deduped = deduplicate_and_filter(raw_items)
    print(f"\nFinal: {len(deduped)} items after dedup/filter")
    
    # Show multi-source coverage
    multi_source = [i for i in deduped if len(i.get("also_covered_by", [])) > 0]
    print(f"\n{len(multi_source)} items covered by multiple sources:")
    for item in multi_source[:5]:
        print(f"  - {item['title'][:50]}... (sources: {item['source_name']}, {item['also_covered_by']})")
