"""Metrics service: all SQL aggregates for GET /metrics/summary.

Design rules:
  - Every enum literal is imported from app.metrics_config — never hard-coded here.
  - Soft-deleted rows (deleted_at IS NOT NULL) are always excluded.
  - Division-by-zero and null results are handled before returning; never NaN.
  - Tier-2 is computed only when the feature flag is enabled AND the columns exist.
  - All heavy work is done in SQL (CTEs / subqueries); rows are never loaded into Python
    just to be counted.
"""
from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from app.metrics_config import (
    CHECK_OUTCOME_AUTO_REJECTED,
    CHECK_OUTCOME_PASSED,
    DECISION_APPROVED,
    DECISION_CHANGES_REQUESTED,
    JOB_STATUS_DONE,
    JOB_STATUS_FAILED,
    STATUS_APPROVED,
)
from app.models import Campaign, CampaignMember, ContentPiece, ContentVersion, GenerationJob, Review, VersionCheck
from app.models.brief import Brief
from app.schemas.metrics import (
    FunnelStage,
    KpiBlock,
    MetricScope,
    MetricsSummaryOut,
    PlatformStatusRow,
    RevisionWeek,
    Tier2Block,
)

# ---------------------------------------------------------------------------
# Feature flags (read once at module import)
# ---------------------------------------------------------------------------
_TIER2_ENABLED = os.environ.get("METRICS_TIER2_ENABLED", "false").lower() in ("1", "true", "yes")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _is_sqlite(db: Session) -> bool:
    return db.bind is not None and db.bind.dialect.name == "sqlite"


def _epoch_diff(db: Session, end_col, start_col):
    """SQL expression for elapsed seconds between two timestamp columns (Postgres & SQLite)."""
    if _is_sqlite(db):
        return (func.julianday(end_col) - func.julianday(start_col)) * 86400.0
    return func.extract("epoch", end_col - start_col)


def _week_start(db: Session, col):
    """SQL expression for the Monday (YYYY-MM-DD) of the week containing `col`."""
    if _is_sqlite(db):
        return func.date(col, "weekday 0", "-6 days")
    return func.date_trunc("week", col)


def _safe_div(numerator: float | None, denominator: float | None) -> float | None:
    """Return numerator/denominator, or None when denominator is 0/None."""
    if not denominator:
        return None
    if numerator is None:
        return None
    return numerator / denominator


def _user_campaign_ids(db: Session, user_id) -> list[int]:
    """All non-deleted campaign IDs the user owns or is a member of."""
    rows = db.execute(
        select(Campaign.id)
        .join(CampaignMember, CampaignMember.campaign_id == Campaign.id)
        .where(CampaignMember.user_id == user_id, Campaign.deleted_at.is_(None))
    ).scalars().all()
    return list(rows)


def _tier2_columns_exist(db: Session) -> bool:
    """Runtime check: returns True when version_checks table is accessible."""
    try:
        db.execute(text("SELECT 1 FROM version_checks LIMIT 1"))
        return True
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------

def compute_summary(
    db: Session,
    user_id,
    scope: str,
    campaign_id: int | None,
    brand_id: int | None,
    from_dt: datetime | None,
    to_dt: datetime | None,
) -> MetricsSummaryOut:
    """Compute and return the full metrics payload."""

    # ---- Determine the campaign IDs in scope --------------------------------
    if scope == "campaign":
        # Already verified by the controller that the user is a member
        campaign_ids = [campaign_id]
    else:
        campaign_ids = _user_campaign_ids(db, user_id)
        if brand_id is not None:
            # Narrow to campaigns under the requested brand that the user is in
            brand_campaigns = db.execute(
                select(Campaign.id)
                .join(CampaignMember, CampaignMember.campaign_id == Campaign.id)
                .where(
                    Campaign.brand_id == brand_id,
                    CampaignMember.user_id == user_id,
                    Campaign.deleted_at.is_(None),
                )
            ).scalars().all()
            campaign_ids = [c for c in campaign_ids if c in set(brand_campaigns)]

    if not campaign_ids:
        return _empty_response(scope, campaign_id, brand_id, from_dt, to_dt)

    # ---- Build base piece filter -------------------------------------------
    piece_filter = [
        ContentPiece.campaign_id.in_(campaign_ids),
        ContentPiece.deleted_at.is_(None),
    ]
    if from_dt:
        piece_filter.append(ContentPiece.created_at >= from_dt)
    if to_dt:
        piece_filter.append(ContentPiece.created_at <= to_dt)

    # ---- Tier 1 KPIs -------------------------------------------------------
    kpis = _compute_kpis(db, campaign_ids, piece_filter, from_dt, to_dt)

    # ---- Funnel -------------------------------------------------------------
    funnel = _compute_funnel(db, campaign_ids, piece_filter)

    # ---- Revisions over time -----------------------------------------------
    revisions_over_time = _compute_revisions_over_time(db, campaign_ids, piece_filter)

    # ---- By platform -------------------------------------------------------
    by_platform = _compute_by_platform(db, campaign_ids, piece_filter)

    # ---- Tier 2 ------------------------------------------------------------
    tier2 = _compute_tier2(db, campaign_ids, piece_filter, kpis.posts_approved)

    return MetricsSummaryOut(
        scope=MetricScope(
            scope=scope,
            campaign_id=campaign_id,
            brand_id=brand_id,
            from_date=from_dt.date().isoformat() if from_dt else None,
            to_date=to_dt.date().isoformat() if to_dt else None,
        ),
        generated_at=datetime.now(timezone.utc),
        kpis=kpis,
        funnel=funnel,
        revisions_over_time=revisions_over_time,
        by_platform=by_platform,
        tier2=tier2,
    )


# ---------------------------------------------------------------------------
# KPI computations
# ---------------------------------------------------------------------------

def _compute_kpis(
    db: Session,
    campaign_ids: list[int],
    piece_filter: list,
    from_dt: datetime | None,
    to_dt: datetime | None,
) -> KpiBlock:
    # -- posts_generated and posts_approved ----------------------------------
    counts = db.execute(
        select(
            func.count().label("total"),
            func.count(ContentPiece.id).filter(
                ContentPiece.status == STATUS_APPROVED
            ).label("approved"),
        ).where(*piece_filter)
    ).one()
    posts_generated: int = counts.total or 0
    posts_approved: int = counts.approved or 0

    # -- approved_without_changes_rate and avg_revision_requests_per_approved_post --
    approved_without_changes_rate: float | None = None
    avg_revisions: float | None = None

    if posts_approved > 0:
        # For each approved piece: count how many "changes_requested" reviews exist
        # across ALL their versions
        approved_pieces_sq = (
            select(ContentPiece.id.label("piece_id"))
            .where(*piece_filter, ContentPiece.status == STATUS_APPROVED)
            .subquery()
        )

        # Total changes_requested reviews across all approved pieces
        changes_data = db.execute(
            select(
                func.count(Review.id).label("total_changes"),
                func.count(
                    Review.id
                ).filter(Review.decision == DECISION_CHANGES_REQUESTED).label("n_changes"),
            )
            .join(ContentVersion, ContentVersion.id == Review.version_id)
            .join(approved_pieces_sq, approved_pieces_sq.c.piece_id == ContentVersion.piece_id)
            .where(Review.decision == DECISION_CHANGES_REQUESTED)
        ).one()

        total_changes: int = changes_data.n_changes or 0
        avg_revisions = total_changes / posts_approved  # safe: posts_approved > 0

        # Count approved pieces that had at least one changes_requested review
        pieces_with_changes = db.execute(
            select(func.count(ContentVersion.piece_id.distinct()))
            .join(approved_pieces_sq, approved_pieces_sq.c.piece_id == ContentVersion.piece_id)
            .join(Review, Review.version_id == ContentVersion.id)
            .where(Review.decision == DECISION_CHANGES_REQUESTED)
        ).scalar() or 0

        approved_without = posts_approved - pieces_with_changes
        approved_without_changes_rate = approved_without / posts_approved  # safe

    # -- median_hours_to_approval and avg_hours_to_approval -------------------
    median_hrs: float | None = None
    avg_hrs: float | None = None

    if posts_approved > 0:
        # For each approved piece: first version created_at and approving review created_at
        approved_pieces_sq2 = (
            select(ContentPiece.id.label("piece_id"))
            .where(*piece_filter, ContentPiece.status == STATUS_APPROVED)
            .subquery()
        )

        # First version per piece
        first_version_sq = (
            select(
                ContentVersion.piece_id,
                func.min(ContentVersion.created_at).label("first_at"),
            )
            .join(approved_pieces_sq2, approved_pieces_sq2.c.piece_id == ContentVersion.piece_id)
            .group_by(ContentVersion.piece_id)
            .subquery()
        )

        # Approving review per piece (latest approved review per piece)
        # Join: Review → ContentVersion → piece_id
        approving_review_sq = (
            select(
                ContentVersion.piece_id,
                func.max(Review.created_at).label("approved_at"),
            )
            .join(Review, Review.version_id == ContentVersion.id)
            .join(approved_pieces_sq2, approved_pieces_sq2.c.piece_id == ContentVersion.piece_id)
            .where(Review.decision == DECISION_APPROVED)
            .group_by(ContentVersion.piece_id)
            .subquery()
        )

        # Compute elapsed hours for each piece
        hours_rows = db.execute(
            select(
                (
                    _epoch_diff(
                        db,
                        approving_review_sq.c.approved_at,
                        first_version_sq.c.first_at,
                    )
                    / 3600.0
                ).label("hours")
            )
            .select_from(first_version_sq)
            .join(
                approving_review_sq,
                approving_review_sq.c.piece_id == first_version_sq.c.piece_id,
            )
        ).scalars().all()

        hours_list = [h for h in hours_rows if h is not None]
        if hours_list:
            avg_hrs = sum(hours_list) / len(hours_list)
            # Median (sort and pick middle)
            sorted_hrs = sorted(hours_list)
            n = len(sorted_hrs)
            if n % 2 == 1:
                median_hrs = float(sorted_hrs[n // 2])
            else:
                median_hrs = (sorted_hrs[n // 2 - 1] + sorted_hrs[n // 2]) / 2

    # -- generation stats ----------------------------------------------------
    gen_success_rate: float | None = None
    avg_gen_seconds: float | None = None

    # Determine which brief IDs are in scope (via campaigns)
    brief_filter = [Brief.campaign_id.in_(campaign_ids)]
    if from_dt:
        brief_filter.append(Brief.created_at >= from_dt)
    if to_dt:
        brief_filter.append(Brief.created_at <= to_dt)

    brief_ids_sq = (
        select(Brief.id).where(*brief_filter).subquery()
    )

    job_stats = db.execute(
        select(
            func.count(GenerationJob.id).label("total"),
            func.count(GenerationJob.id).filter(
                GenerationJob.status == JOB_STATUS_DONE
            ).label("done"),
            func.avg(
                _epoch_diff(db, GenerationJob.finished_at, GenerationJob.created_at)
            ).filter(
                GenerationJob.status.in_([JOB_STATUS_DONE, JOB_STATUS_FAILED]),
                GenerationJob.finished_at.is_not(None),
            ).label("avg_seconds"),
        )
        .where(
            GenerationJob.brief_id.in_(select(brief_ids_sq)),
            GenerationJob.status.in_([JOB_STATUS_DONE, JOB_STATUS_FAILED]),
        )
    ).one()

    total_jobs: int = job_stats.total or 0
    done_jobs: int = job_stats.done or 0
    if total_jobs > 0:
        gen_success_rate = done_jobs / total_jobs
        avg_gen_seconds = float(job_stats.avg_seconds) if job_stats.avg_seconds is not None else None

    return KpiBlock(
        posts_generated=posts_generated,
        posts_approved=posts_approved,
        approved_without_changes_rate=approved_without_changes_rate,
        avg_revision_requests_per_approved_post=avg_revisions,
        median_hours_to_approval=median_hrs,
        avg_hours_to_approval=avg_hrs,
        generation_success_rate=gen_success_rate,
        avg_generation_seconds=avg_gen_seconds,
    )


# ---------------------------------------------------------------------------
# Funnel
# ---------------------------------------------------------------------------

def _compute_funnel(db: Session, campaign_ids: list[int], piece_filter: list) -> list[FunnelStage]:
    total = db.execute(
        select(func.count()).where(*piece_filter)
    ).scalar() or 0

    # "Reviewed" = at least one review on any version
    reviewed_sq = (
        select(ContentVersion.piece_id)
        .distinct()
        .join(Review, Review.version_id == ContentVersion.id)
        .subquery()
    )
    reviewed = db.execute(
        select(func.count(ContentPiece.id))
        .where(*piece_filter)
        .where(ContentPiece.id.in_(select(reviewed_sq)))
    ).scalar() or 0

    approved = db.execute(
        select(func.count()).where(*piece_filter, ContentPiece.status == STATUS_APPROVED)
    ).scalar() or 0

    return [
        FunnelStage(stage="generated", count=total),
        FunnelStage(stage="reviewed", count=reviewed),
        FunnelStage(stage="approved", count=approved),
    ]


# ---------------------------------------------------------------------------
# Revisions over time (weekly)
# ---------------------------------------------------------------------------

def _compute_revisions_over_time(
    db: Session, campaign_ids: list[int], piece_filter: list
) -> list[RevisionWeek]:
    """Weekly bins: for each approved piece, count changes_requested reviews,
    grouped by the ISO week of the approving review's created_at."""

    approved_pieces_sq = (
        select(ContentPiece.id.label("piece_id"))
        .where(*piece_filter, ContentPiece.status == STATUS_APPROVED)
        .subquery()
    )

    # Approving review date per piece
    approving_sq = (
        select(
            ContentVersion.piece_id,
            func.max(Review.created_at).label("approved_at"),
        )
        .join(Review, Review.version_id == ContentVersion.id)
        .join(approved_pieces_sq, approved_pieces_sq.c.piece_id == ContentVersion.piece_id)
        .where(Review.decision == DECISION_APPROVED)
        .group_by(ContentVersion.piece_id)
        .subquery()
    )

    # Changes-requested count per approved piece
    changes_sq = (
        select(
            ContentVersion.piece_id,
            func.count(Review.id).label("n_changes"),
        )
        .join(Review, Review.version_id == ContentVersion.id)
        .join(approved_pieces_sq, approved_pieces_sq.c.piece_id == ContentVersion.piece_id)
        .where(Review.decision == DECISION_CHANGES_REQUESTED)
        .group_by(ContentVersion.piece_id)
        .subquery()
    )

    # Combine and group by week
    week_expr = _week_start(db, approving_sq.c.approved_at)
    rows = db.execute(
        select(
            week_expr.label("week_start"),
            func.avg(func.coalesce(changes_sq.c.n_changes, 0)).label("avg_revisions"),
            func.count(approving_sq.c.piece_id).label("approved_count"),
        )
        .select_from(approving_sq)
        .outerjoin(changes_sq, changes_sq.c.piece_id == approving_sq.c.piece_id)
        .group_by(week_expr)
        .order_by(week_expr)
    ).all()

    result = []
    for row in rows:
        week_start = row.week_start
        if week_start is None:
            continue
        if hasattr(week_start, "date"):
            week_str = week_start.date().isoformat()
        else:
            week_str = str(week_start)[:10]
        result.append(RevisionWeek(
            week_start=week_str,
            avg_revisions=float(row.avg_revisions or 0),
            approved_count=int(row.approved_count or 0),
        ))
    return result


# ---------------------------------------------------------------------------
# By platform
# ---------------------------------------------------------------------------

def _compute_by_platform(
    db: Session, campaign_ids: list[int], piece_filter: list
) -> list[PlatformStatusRow]:
    rows = db.execute(
        select(
            ContentPiece.platform,
            ContentPiece.status,
            func.count().label("count"),
        )
        .where(*piece_filter)
        .group_by(ContentPiece.platform, ContentPiece.status)
        .order_by(ContentPiece.platform, ContentPiece.status)
    ).all()

    return [
        PlatformStatusRow(
            platform=row.platform.value if hasattr(row.platform, "value") else str(row.platform),
            status=row.status.value if hasattr(row.status, "value") else str(row.status),
            count=row.count,
        )
        for row in rows
    ]


# ---------------------------------------------------------------------------
# Tier 2
# ---------------------------------------------------------------------------

def _compute_tier2(
    db: Session,
    campaign_ids: list[int],
    piece_filter: list,
    posts_approved: int,
) -> Tier2Block:
    if not _TIER2_ENABLED:
        return Tier2Block(available=False)

    if not _tier2_columns_exist(db):
        return Tier2Block(available=False)

    try:
        return _tier2_calculations(db, campaign_ids, piece_filter, posts_approved)
    except Exception:
        # Never throw; degrade gracefully
        return Tier2Block(available=False)


def _tier2_calculations(
    db: Session,
    campaign_ids: list[int],
    piece_filter: list,
    posts_approved: int,
) -> Tier2Block:
    """Compute Tier 2 metrics — only called when flag + columns are present."""
    # first_pass_rate: versions with check_outcome='passed' and attempt_no=1 / total pieces
    total_pieces = db.execute(
        select(func.count()).where(*piece_filter)
    ).scalar() or 0

    first_pass_count = db.execute(
        select(func.count(ContentVersion.id.distinct()))
        .join(ContentPiece, ContentPiece.id == ContentVersion.piece_id)
        .where(
            *piece_filter,
            ContentVersion.attempt_no == 1,
            ContentVersion.check_outcome == CHECK_OUTCOME_PASSED,
        )
    ).scalar() or 0

    first_pass_rate = _safe_div(float(first_pass_count), float(total_pieces))

    # auto_caught_count: total versions with check_outcome='auto_rejected'
    auto_caught = db.execute(
        select(func.count(ContentVersion.id))
        .join(ContentPiece, ContentPiece.id == ContentVersion.piece_id)
        .where(*piece_filter, ContentVersion.check_outcome == CHECK_OUTCOME_AUTO_REJECTED)
    ).scalar() or 0

    # cost_per_approved_post: sum(cost_usd) / approved pieces
    cost_per_approved: float | None = None
    if posts_approved > 0:
        brief_ids_sq = (
            select(Brief.id)
            .where(Brief.campaign_id.in_(campaign_ids))
            .subquery()
        )
        total_cost = db.execute(
            select(func.sum(GenerationJob.cost_usd))
            .where(
                GenerationJob.brief_id.in_(select(brief_ids_sq)),
                GenerationJob.status == JOB_STATUS_DONE,
            )
        ).scalar()
        if total_cost is not None:
            cost_per_approved = float(total_cost) / posts_approved

    # top_failing_checks: version_checks where passed=false, grouped by check_name
    failing_rows = db.execute(
        select(
            VersionCheck.check_name,
            func.count(VersionCheck.id).label("fail_count"),
        )
        .join(ContentVersion, ContentVersion.id == VersionCheck.version_id)
        .join(ContentPiece, ContentPiece.id == ContentVersion.piece_id)
        .where(
            VersionCheck.passed.is_(False),
            *piece_filter,
        )
        .group_by(VersionCheck.check_name)
        .order_by(func.count(VersionCheck.id).desc())
        .limit(10)
    ).all()

    top_failing = [{"check_name": r.check_name, "fail_count": r.fail_count} for r in failing_rows]

    return Tier2Block(
        available=True,
        first_pass_rate=first_pass_rate,
        auto_caught_count=int(auto_caught),
        cost_per_approved_post=cost_per_approved,
        top_failing_checks=top_failing,
    )


# ---------------------------------------------------------------------------
# Empty / zero response
# ---------------------------------------------------------------------------

def _empty_response(
    scope: str,
    campaign_id: int | None,
    brand_id: int | None,
    from_dt: datetime | None,
    to_dt: datetime | None,
) -> MetricsSummaryOut:
    return MetricsSummaryOut(
        scope=MetricScope(
            scope=scope,
            campaign_id=campaign_id,
            brand_id=brand_id,
            from_date=from_dt.date().isoformat() if from_dt else None,
            to_date=to_dt.date().isoformat() if to_dt else None,
        ),
        generated_at=datetime.now(timezone.utc),
        kpis=KpiBlock(),
        funnel=[
            FunnelStage(stage="generated", count=0),
            FunnelStage(stage="reviewed", count=0),
            FunnelStage(stage="approved", count=0),
        ],
        revisions_over_time=[],
        by_platform=[],
        tier2=Tier2Block(available=False),
    )
