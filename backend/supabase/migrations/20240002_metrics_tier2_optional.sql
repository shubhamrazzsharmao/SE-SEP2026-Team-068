-- OPTIONAL migration: Tier 2 columns and table additions for the Metrics Dashboard.
--
-- ⚠  DO NOT APPLY this file automatically. It extends the schema with optional
--    Tier 2 analytics columns. Apply only when you are ready to record
--    automatic quality-check data and want to enable METRICS_TIER2_ENABLED=true.
--
-- All statements are additive and idempotent (IF NOT EXISTS / ADD COLUMN IF NOT EXISTS).
-- The base schema already includes these columns in the current schema.sql (they were
-- added in sprint planning), so this file serves as documentation / a re-application guard.

-- content_versions: attempt tracking
ALTER TABLE content_versions
    ADD COLUMN IF NOT EXISTS attempt_no    integer NOT NULL DEFAULT 1;

ALTER TABLE content_versions
    ADD COLUMN IF NOT EXISTS check_outcome text
        CHECK (check_outcome IN ('passed', 'auto_rejected', 'needs_human'));

-- generation_jobs: cost tracking
ALTER TABLE generation_jobs
    ADD COLUMN IF NOT EXISTS input_tokens  integer;

ALTER TABLE generation_jobs
    ADD COLUMN IF NOT EXISTS output_tokens integer;

ALTER TABLE generation_jobs
    ADD COLUMN IF NOT EXISTS cost_usd      numeric(10, 6);

-- version_checks table (created if not already present)
CREATE TABLE IF NOT EXISTS version_checks (
    id         serial primary key,
    version_id integer     NOT NULL REFERENCES content_versions (id),
    check_name varchar     NOT NULL,
    check_type varchar     NOT NULL CHECK (check_type IN ('code', 'llm')),
    passed     boolean     NOT NULL,
    score      numeric,
    detail     text,
    created_at timestamptz NOT NULL DEFAULT now()
);

-- Enable RLS on version_checks (matches the rest of the schema)
ALTER TABLE version_checks ENABLE ROW LEVEL SECURITY;

-- Useful index for top-failing-checks queries
CREATE INDEX IF NOT EXISTS idx_version_checks_version
    ON version_checks (version_id);

CREATE INDEX IF NOT EXISTS idx_version_checks_passed
    ON version_checks (check_name) WHERE passed = false;
