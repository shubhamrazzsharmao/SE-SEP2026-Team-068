/**
 * metrics-config.ts
 * Single source of truth for enum-to-label mappings used in the Metrics Dashboard.
 * Never scatter these literals across components.
 */

// ---- Content status -------------------------------------------------------
export const CONTENT_STATUS_LABEL: Record<string, string> = {
  draft: "Draft",
  pending_review: "Pending review",
  approved: "Approved",
  rejected: "Rejected",
};

export const CONTENT_STATUS_COLOR: Record<string, string> = {
  draft: "var(--chart-1)",
  pending_review: "var(--chart-2)",
  approved: "var(--chart-3)",
  rejected: "var(--chart-5)",
};

// ---- Review decisions -----------------------------------------------------
export const REVIEW_DECISION_LABEL: Record<string, string> = {
  approved: "Approved",
  rejected: "Rejected",
  changes_requested: "Changes requested",
};

// ---- Job statuses ---------------------------------------------------------
export const JOB_STATUS_LABEL: Record<string, string> = {
  queued: "Queued",
  running: "Running",
  done: "Done",
  failed: "Failed",
};

// ---- Platforms (re-exported from format for metrics context) ---------------
export const PLATFORM_LABEL: Record<string, string> = {
  blog: "Blog",
  linkedin: "LinkedIn",
  facebook: "Facebook",
  instagram: "Instagram",
};

// ---- Funnel stages --------------------------------------------------------
export const FUNNEL_STAGE_LABEL: Record<string, string> = {
  generated: "Generated",
  reviewed: "Reviewed",
  approved: "Approved",
};

// ---- Date range shortcuts -------------------------------------------------
export const DATE_RANGE_OPTIONS = [
  { label: "Last 7 days", days: 7 },
  { label: "Last 30 days", days: 30 },
  { label: "Last 90 days", days: 90 },
] as const;

export const DEFAULT_RANGE_DAYS = 30;

// ---- Feature flags --------------------------------------------------------
/** True → fetch from fixture JSON instead of live API (dev only). */
export const USE_FIXTURES =
  process.env.NEXT_PUBLIC_METRICS_USE_FIXTURES === "true" &&
  process.env.NODE_ENV === "development";

/** True → show Tier 2 cards when the API says available=true. */
export const TIER2_ENABLED =
  process.env.NEXT_PUBLIC_METRICS_TIER2_ENABLED === "true";
