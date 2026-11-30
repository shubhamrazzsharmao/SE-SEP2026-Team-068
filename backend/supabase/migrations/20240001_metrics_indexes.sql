-- Migration: add performance indexes for the Metrics Dashboard feature.
--
-- This is an ADDITIVE migration. It does not create, alter, or drop any
-- tables, columns, or existing indexes. It only adds new indexes that
-- speed up the aggregate queries in GET /metrics/summary.
--
-- Safe to apply multiple times: each index is created with IF NOT EXISTS.
-- Apply in the Supabase SQL Editor (or via your CI migration step).

-- Speed up per-campaign piece lookups (already exists in schema.sql as
-- content_pieces_campaign_status_idx, but adding a named variant is
-- harmless with IF NOT EXISTS).
CREATE INDEX IF NOT EXISTS idx_metrics_pieces_campaign_status
    ON content_pieces (campaign_id, status);

-- Speed up joining content_versions back to their piece.
CREATE INDEX IF NOT EXISTS idx_metrics_versions_piece
    ON content_versions (piece_id);

-- Speed up joining reviews back to a content_version.
CREATE INDEX IF NOT EXISTS idx_metrics_reviews_version
    ON reviews (version_id);

-- Speed up filtering generation_jobs by brief.
CREATE INDEX IF NOT EXISTS idx_metrics_jobs_brief
    ON generation_jobs (brief_id);

-- Speed up filtering generation_jobs by status (success-rate queries).
CREATE INDEX IF NOT EXISTS idx_metrics_jobs_status
    ON generation_jobs (status);
