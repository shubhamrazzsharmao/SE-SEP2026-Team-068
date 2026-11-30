# Metrics Dashboard — Implementation Summary

This document summarizes the **Metrics Dashboard** feature added to ContentFlow (backend + frontend), how to configure it, and what was verified.

---

## 1. Files Added

### Backend
- `backend/app/metrics_config.py` — Single source of truth for enum-to-meaning mappings (`ContentStatus`, `ReviewDecision`, `JobStatus`, `check_outcome`), `DEFAULT_DATE_RANGE_DAYS` (`30`), and `METRICS_CACHE_TTL` (`60` seconds).
- `backend/app/schemas/metrics.py` — Pydantic response schemas (`MetricsSummaryOut`, `KpiBlock`, `FunnelStage`, `RevisionWeek`, `PlatformStatusRow`, `Tier2Block`, `MetricScope`).
- `backend/app/services/metrics_service.py` — SQL aggregate computations for Tier 1 KPIs, funnel, weekly revisions, platform/status breakdown, and flag-gated Tier 2 metrics (compatible with both Postgres and SQLite; excludes soft-deleted rows; handles null/divide-by-zero safely).
- `backend/app/controllers/metrics.py` — Read-only `GET /api/v1/metrics/summary` endpoint with `campaign_for_member` authorization, date parsing/defaults, and in-process TTL cache.
- `backend/supabase/migrations/20240001_metrics_indexes.sql` — Additive, idempotent index migration (`content_pieces(campaign_id, status)`, `content_versions(piece_id)`, `reviews(version_id)`, `generation_jobs(brief_id)`, `generation_jobs(status)`).
- `backend/supabase/migrations/20240002_metrics_tier2_optional.sql` — Optional, non-auto-applied Tier 2 migration (`content_versions.attempt_no`, `content_versions.check_outcome`, `generation_jobs` token/cost columns, `version_checks` table).
- `backend/tests/test_metrics.py` — 10 pytest cases covering empty/no-approved/zero-revision/multi-revision/soft-delete edge cases, campaign & overview authorization, funnel shape, Tier 2 default gating, and default date range.

### Frontend
- `frontend/src/lib/metrics-config.ts` — Frontend enum-to-label/color mappings, date range options, and feature flags (`USE_FIXTURES`, `TIER2_ENABLED`).
- `frontend/src/types/metrics.ts` — TypeScript types mirroring `MetricsSummaryOut`.
- `frontend/src/lib/api/metrics.ts` — Server-only `getMetricsSummary` fetcher with dev-only fixture fallback.
- `frontend/src/mocks/metrics-realistic.json` & `frontend/src/mocks/metrics-empty.json` — Realistic (~60 posts, 8 weeks, 4 platforms) and empty-state fixtures.
- `frontend/src/components/metrics/` — Zero-dependency, accessible, theme-token-styled components:
  - `kpi-card.tsx`
  - `chart-shell.tsx`
  - `funnel-chart.tsx`
  - `revisions-chart.tsx`
  - `platform-status-chart.tsx`
  - `tier2-section.tsx`
  - `filter-bar.tsx`
  - `metrics-dashboard.tsx`
- `frontend/src/app/(app)/campaigns/[id]/metrics/page.tsx` — Campaign-scoped **Metrics** tab (`scope=campaign`).
- `frontend/src/app/(app)/metrics/page.tsx` — Cross-campaign **Metrics overview** page (`scope=overview`) with brand filter and per-campaign progress table.

---

## 2. Existing Files Touched (Minimal Changes)

- `backend/app/controllers/__init__.py` — Registered `metrics.router` in `ROUTERS`.
- `backend/app/schemas/__init__.py` — Exported `MetricsSummaryOut`.
- `frontend/src/app/(app)/campaigns/[id]/page.tsx` — Added `Content` / `Metrics` section links in `PageHeader` actions.
- `frontend/src/lib/app-nav.ts` — Added `{ label: "Metrics", href: "/metrics", icon: LuChartColumn }` to `mainNav`.
- `frontend/.env.example` — Documented `NEXT_PUBLIC_METRICS_USE_FIXTURES` and `NEXT_PUBLIC_METRICS_TIER2_ENABLED`.

---

## 3. How to Enable Fixture Mode & Tier 2

### Fixture Mode (Development Only)
Set in `frontend/.env.local`:
```env
NEXT_PUBLIC_METRICS_USE_FIXTURES=true
```
Production builds ignore/reject fixture mode and always query the live endpoint.

### Tier 2 Quality-Check Metrics
1. Apply `backend/supabase/migrations/20240002_metrics_tier2_optional.sql` if your database does not already have those columns/table.
2. Enable the flags:
   - Backend `.env`: `METRICS_TIER2_ENABLED=true`
   - Frontend `.env.local`: `NEXT_PUBLIC_METRICS_TIER2_ENABLED=true`

When disabled or when the columns/table are absent, Tier 2 returns `{ "available": false }` and renders placeholder cards (`"No data yet. Enabled when automatic check data is recorded."`).

---

## 4. Enum Mappings to Confirm

All mappings are centralized in `backend/app/metrics_config.py` and `frontend/src/lib/metrics-config.ts`:
- `ContentStatus`: `draft`, `pending_review`, `approved`, `rejected`
- `ReviewDecision`: `approved`, `rejected`, `changes_requested`
- `JobStatus`: `done` (success), `failed` (failure); `queued`/`running` excluded from terminal success-rate denominator
- `check_outcome`: `'passed'`, `'auto_rejected'`, `'needs_human'`

---

## 5. Verification Results

- **Backend `pytest tests/test_metrics.py -v`**: 10 passed, 0 failed.
- **Backend full `pytest -v`**: 143 passed, 1 failed (pre-existing `tests/test_auth.py::test_asymmetric_token_is_verified_through_jwks`, unrelated to metrics).
- **Frontend `npx eslint`** on all new & modified files: 0 errors, 0 warnings.
- **Frontend `npx tsc --noEmit`**: 0 errors.
- **Frontend `npx next build --webpack`**: Compiled all routes cleanly (`✓ Compiled successfully in 9.2s`); Next's post-compile type checker flagged a pre-existing export error in untouched `frontend/src/app/forgot-password/page.tsx` (`AuthShell` exported from a `page.tsx` file).
- **Note on frontend render tests**: No frontend test runner (Vitest/Jest/RTL) is installed in `frontend/package.json`, so frontend component render tests were not added.
