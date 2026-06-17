"""Cherry database package."""
from app.db.schema import get_schema_sql
from app.db.database import (
    init_db,
    get_connection,
    close_pool,
    record_source_success,
    record_source_failure,
    get_unhealthy_sources,
    save_item,
    save_items_batch,
    save_daily_snapshot,
    get_snapshot,
    save_change_events,
    get_change_events,
)

__all__ = [
    "get_schema_sql",
    "init_db",
    "get_connection",
    "close_pool",
    "record_source_success",
    "record_source_failure",
    "get_unhealthy_sources",
    "save_item",
    "save_items_batch",
    "save_daily_snapshot",
    "get_snapshot",
    "save_change_events",
    "get_change_events",
]
