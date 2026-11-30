"""Pydantic schemas for GET /metrics/summary."""
from __future__ import annotations

from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel


class MetricScope(BaseModel):
    scope: str  # "campaign" | "overview"
    campaign_id: Optional[int] = None
    brand_id: Optional[int] = None
    from_date: Optional[str] = None
    to_date: Optional[str] = None


class KpiBlock(BaseModel):
    posts_generated: int = 0
    posts_approved: int = 0
    approved_without_changes_rate: Optional[float] = None  # null if no approved posts
    avg_revision_requests_per_approved_post: Optional[float] = None
    median_hours_to_approval: Optional[float] = None
    avg_hours_to_approval: Optional[float] = None
    generation_success_rate: Optional[float] = None
    avg_generation_seconds: Optional[float] = None


class FunnelStage(BaseModel):
    stage: str
    count: int


class RevisionWeek(BaseModel):
    week_start: str  # YYYY-MM-DD
    avg_revisions: float
    approved_count: int


class PlatformStatusRow(BaseModel):
    platform: str
    status: str
    count: int


class Tier2Block(BaseModel):
    available: bool = False
    first_pass_rate: Optional[float] = None
    auto_caught_count: Optional[int] = None
    cost_per_approved_post: Optional[float] = None
    top_failing_checks: List[Any] = []


class MetricsSummaryOut(BaseModel):
    scope: MetricScope
    generated_at: datetime
    kpis: KpiBlock
    funnel: List[FunnelStage]
    revisions_over_time: List[RevisionWeek]
    by_platform: List[PlatformStatusRow]
    tier2: Tier2Block
