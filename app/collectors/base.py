"""
Cherry AI Research Intelligence Platform
Data model — RawItem schema used by all collectors.

Every collector, regardless of source, returns a list of RawItem.
This is the single contract the rest of the pipeline depends on.
"""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Dict, List, Any


class RawItem(BaseModel):
    """
    Standardized item shape returned by every collector.
    
    Attributes:
        source_name: Internal identifier (e.g., "openai_blog", "github_trending")
        source_tier: Credibility tier 1/2/3 from config
        title: Item title
        url: Original URL
        canonical_url: Normalized URL (strip utm_*, trailing slash, force https)
        summary: Short description/snippet
        full_text: Full article text (fetched lazily for top-N items only)
        author: Author name if available
        published_at: Publication timestamp
        collected_at: When this was collected
        metrics: Flexible dict for source-specific signals (stars, points, likes, etc.)
        category_hint: Optional pre-classification hint from collector
        also_covered_by: List of other sources covering same story (set during dedup)
        raw_payload: Full original response for debugging/reprocessing
    """
    source_name: str = Field(..., description="Internal source identifier")
    source_tier: int = Field(..., ge=1, le=3, description="Credibility tier 1/2/3")
    title: str
    url: str
    canonical_url: str = Field(..., description="Normalized URL")
    summary: Optional[str] = None
    full_text: Optional[str] = None
    author: Optional[str] = None
    published_at: Optional[datetime] = None
    collected_at: datetime = Field(default_factory=datetime.now)
    metrics: Dict[str, Any] = Field(default_factory=dict)
    category_hint: Optional[str] = None
    also_covered_by: List[str] = Field(default_factory=list)
    raw_payload: Dict[str, Any] = Field(default_factory=dict)

    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }
