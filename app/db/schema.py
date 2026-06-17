"""
Cherry AI Research Intelligence Platform
Postgres + pgvector schema — production-ready data model.

This schema implements:
- Append-only daily snapshots for historical tracking
- Source health monitoring (failure streaks)
- Vector embeddings for RAG
- Change detection support
- Cost tracking per report
"""

SQL_SCHEMA = """
-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- ─────────────────────────────────────────────
-- Sources table — tracks collector health
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS sources (
    id SERIAL PRIMARY KEY,
    name TEXT UNIQUE NOT NULL,           -- e.g., "openai_blog", "github_trending"
    tier INT NOT NULL,                   -- 1, 2, or 3
    type TEXT NOT NULL,                  -- 'rss', 'api', 'scrape', 'search'
    url TEXT,                            -- Base URL or endpoint
    active BOOLEAN DEFAULT TRUE,
    last_success_at TIMESTAMPTZ,
    last_failure_at TIMESTAMPTZ,
    failure_streak INT DEFAULT 0,        -- Alert when this crosses threshold
    created_at TIMESTAMPTZ DEFAULT now()
);

-- Index for quick tier lookups
CREATE INDEX IF NOT EXISTS idx_sources_tier ON sources(tier);

-- ─────────────────────────────────────────────
-- Items table — all collected items
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS items (
    id SERIAL PRIMARY KEY,
    source_id INT REFERENCES sources(id),
    source_name TEXT NOT NULL,           -- Denormalized for easier queries
    source_tier INT NOT NULL,            -- Denormalized tier
    
    -- Classification
    primary_category TEXT,
    tags TEXT[],                         -- Multiple tags allowed
    
    -- Core content
    title TEXT NOT NULL,
    canonical_url TEXT UNIQUE NOT NULL,  -- Enforce dedup at DB level
    url TEXT NOT NULL,                   -- Original URL
    summary TEXT,
    full_text TEXT,                      -- Fetched lazily for top-N
    author TEXT,
    
    -- Timestamps
    published_at TIMESTAMPTZ,
    collected_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    
    -- Metrics & signals
    metrics JSONB DEFAULT '{}',          -- Flexible: stars, points, likes, etc.
    also_covered_by TEXT[],              -- Multi-source corroboration
    
    -- Debugging & reprocessing
    raw_payload JSONB,
    
    -- Embeddings for RAG
    embedding VECTOR(768)
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_items_tags ON items USING gin (tags);
CREATE INDEX IF NOT EXISTS idx_items_published ON items (published_at);
CREATE INDEX IF NOT EXISTS idx_items_source ON items (source_id);
CREATE INDEX IF NOT EXISTS idx_items_category ON items (primary_category);
CREATE INDEX IF NOT EXISTS idx_items_embedding ON items USING hnsw (embedding vector_cosine_ops);

-- ─────────────────────────────────────────────
-- Daily snapshots — append-only historical record
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS daily_snapshots (
    snapshot_date DATE NOT NULL,
    item_id INT REFERENCES items(id),
    score NUMERIC NOT NULL,
    score_breakdown JSONB,               -- {credibility, relevance, freshness, impact}
    rank_in_category INT,                -- Rank within its primary category
    global_rank INT,                     -- Overall rank
    created_at TIMESTAMPTZ DEFAULT now(),
    PRIMARY KEY (snapshot_date, item_id)
);

-- Index for time-range queries
CREATE INDEX IF NOT EXISTS idx_snapshots_date ON daily_snapshots(snapshot_date);

-- ─────────────────────────────────────────────
-- Change events — structured diff results
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS change_events (
    id SERIAL PRIMARY KEY,
    snapshot_date DATE NOT NULL,
    item_id INT REFERENCES items(id),
    change_type TEXT NOT NULL,           -- 'new', 'rising', 'falling', 'dropped_off'
    delta JSONB,                         -- e.g., {"rank_change": -5, "score_change": 0.3}
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_changes_date ON change_events(snapshot_date);
CREATE INDEX IF NOT EXISTS idx_changes_type ON change_events(change_type);

-- ─────────────────────────────────────────────
-- Reports — generated digests
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS reports (
    id SERIAL PRIMARY KEY,
    report_type TEXT NOT NULL,           -- 'daily', 'weekly', 'monthly'
    period_start DATE,
    period_end DATE,
    generated_at TIMESTAMPTZ DEFAULT now(),
    markdown_content TEXT,
    html_content TEXT,
    
    -- Cost tracking
    model_used TEXT,                     -- e.g., "gemini-3.5-flash"
    input_tokens INT,
    output_tokens INT,
    
    -- Status
    status TEXT DEFAULT 'generated',     -- 'generated', 'sent', 'failed'
    sent_at TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_reports_type ON reports(report_type);
CREATE INDEX IF NOT EXISTS idx_reports_generated ON reports(generated_at);

-- ─────────────────────────────────────────────
-- Report sections — for RAG retrieval
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS report_sections (
    id SERIAL PRIMARY KEY,
    report_id INT REFERENCES reports(id) ON DELETE CASCADE,
    section_name TEXT NOT NULL,          -- e.g., "Model Releases", "GitHub Trending"
    section_content TEXT NOT NULL,       -- The actual section text
    item_ids INT[],                      -- Which items are referenced
    embedding VECTOR(768),               -- For semantic search
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_sections_report ON report_sections(report_id);
CREATE INDEX IF NOT EXISTS idx_sections_embedding ON report_sections USING hnsw (embedding vector_cosine_ops);

-- ─────────────────────────────────────────────
-- Chat sessions — conversation history
-- ─────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS chat_sessions (
    id SERIAL PRIMARY KEY,
    started_at TIMESTAMPTZ DEFAULT now(),
    user_id TEXT                         -- Optional, for multi-user future
);

CREATE TABLE IF NOT EXISTS chat_messages (
    id SERIAL PRIMARY KEY,
    session_id INT REFERENCES chat_sessions(id) ON DELETE CASCADE,
    role TEXT NOT NULL,                  -- 'user' or 'assistant'
    content TEXT NOT NULL,
    retrieved_item_ids INT[],            -- Which items were retrieved for context
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_messages_session ON chat_messages(session_id);

-- ─────────────────────────────────────────────
-- Source health view — quick dashboard query
-- ─────────────────────────────────────────────
CREATE OR REPLACE VIEW source_health AS
SELECT 
    id,
    name,
    tier,
    type,
    active,
    last_success_at,
    last_failure_at,
    failure_streak,
    CASE 
        WHEN failure_streak >= 3 THEN 'critical'
        WHEN failure_streak >= 1 THEN 'warning'
        ELSE 'healthy'
    END as health_status,
    age(now(), last_success_at) as time_since_last_success
FROM sources
ORDER BY failure_streak DESC, last_success_at ASC;
"""

def get_schema_sql() -> str:
    """Return the full schema SQL."""
    return SQL_SCHEMA
