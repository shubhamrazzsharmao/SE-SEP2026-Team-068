"""Controller for GET /metrics/summary.

HTTP only: validates query parameters, enforces authorization, calls metrics_service,
returns MetricsSummaryOut. No business logic here.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from threading import Lock
from typing import Optional

from fastapi import APIRouter, Query

from app.controllers.deps import DB, CurrentUser
from app.core.errors import AppError, errs
from app.metrics_config import DEFAULT_DATE_RANGE_DAYS, METRICS_CACHE_TTL
from app.schemas.metrics import MetricsSummaryOut
from app.services import metrics_service
from app.services.access import campaign_for_member

router = APIRouter(tags=["Metrics Dashboard"])

# ---------------------------------------------------------------------------
# Simple TTL cache (in-process, keyed by (user_id, params))
# ---------------------------------------------------------------------------

class _TTLCache:
    """Thread-safe in-process cache with per-entry TTL."""

    def __init__(self, ttl_seconds: int):
        self._ttl = ttl_seconds
        self._store: dict[str, tuple[datetime, MetricsSummaryOut]] = {}
        self._lock = Lock()

    def get(self, key: str) -> MetricsSummaryOut | None:
        if self._ttl <= 0:
            return None
        with self._lock:
            entry = self._store.get(key)
            if entry and (datetime.now(timezone.utc) - entry[0]).total_seconds() < self._ttl:
                return entry[1]
            self._store.pop(key, None)
            return None

    def set(self, key: str, value: MetricsSummaryOut) -> None:
        if self._ttl <= 0:
            return
        with self._lock:
            self._store[key] = (datetime.now(timezone.utc), value)


_cache = _TTLCache(METRICS_CACHE_TTL)


def _cache_key(user_id, scope, campaign_id, brand_id, from_date, to_date) -> str:
    raw = json.dumps(
        [str(user_id), scope, campaign_id, brand_id, from_date, to_date], sort_keys=True
    )
    return hashlib.sha256(raw.encode()).hexdigest()


# ---------------------------------------------------------------------------
# Route
# ---------------------------------------------------------------------------

@router.get(
    "/metrics/summary",
    response_model=MetricsSummaryOut,
    summary="Metrics dashboard summary",
    description=(
        "Returns KPIs, funnel, revision trends, and platform breakdown for the requested scope. "
        "scope=campaign requires the user to be a member of that campaign. "
        "scope=overview covers all campaigns the user owns or is a member of. "
        "Results are cached for a short TTL (default 60 s)."
    ),
    responses=errs(400, 401, 403),
)
def metrics_summary(
    db: DB,
    user: CurrentUser,
    scope: str = Query("overview", pattern="^(campaign|overview)$"),
    campaign_id: Optional[int] = Query(None),
    brand_id: Optional[int] = Query(None),
    from_date: Optional[str] = Query(None, alias="from", description="YYYY-MM-DD"),
    to_date: Optional[str] = Query(None, alias="to", description="YYYY-MM-DD"),
) -> MetricsSummaryOut:
    # ---- Validate scope + campaign_id pairing ------------------------------
    if scope == "campaign":
        if campaign_id is None:
            raise AppError(400, "MISSING_PARAM", "campaign_id is required when scope=campaign.")
        # Authorization: raises 404 (non-member) or 403 (wrong role)
        campaign_for_member(db, campaign_id, user)  # any role is fine for read

    # ---- Parse dates -------------------------------------------------------
    from_dt: datetime | None = None
    to_dt: datetime | None = None

    if from_date:
        try:
            from_dt = datetime.fromisoformat(from_date).replace(tzinfo=timezone.utc)
        except ValueError:
            raise AppError(400, "INVALID_PARAM", "from must be a valid date: YYYY-MM-DD.")
    if to_date:
        try:
            to_dt = datetime.fromisoformat(to_date).replace(
                hour=23, minute=59, second=59, tzinfo=timezone.utc
            )
        except ValueError:
            raise AppError(400, "INVALID_PARAM", "to must be a valid date: YYYY-MM-DD.")

    # Apply default date range when neither end is specified
    if from_dt is None and to_dt is None:
        to_dt = datetime.now(timezone.utc)
        from_dt = to_dt - timedelta(days=DEFAULT_DATE_RANGE_DAYS)

    # ---- Cache lookup -------------------------------------------------------
    key = _cache_key(user.id, scope, campaign_id, brand_id, from_date, to_date)
    cached = _cache.get(key)
    if cached is not None:
        return cached

    # ---- Compute -----------------------------------------------------------
    result = metrics_service.compute_summary(
        db=db,
        user_id=user.id,
        scope=scope,
        campaign_id=campaign_id,
        brand_id=brand_id,
        from_dt=from_dt,
        to_dt=to_dt,
    )

    _cache.set(key, result)
    return result
