// Types matching the backend MetricsSummaryOut schema (app/schemas/metrics.py).

export type MetricScope = {
  scope: "campaign" | "overview";
  campaign_id: number | null;
  brand_id: number | null;
  from_date: string | null;
  to_date: string | null;
};

export type KpiBlock = {
  posts_generated: number;
  posts_approved: number;
  approved_without_changes_rate: number | null;
  avg_revision_requests_per_approved_post: number | null;
  median_hours_to_approval: number | null;
  avg_hours_to_approval: number | null;
  generation_success_rate: number | null;
  avg_generation_seconds: number | null;
};

export type FunnelStage = {
  stage: string;
  count: number;
};

export type RevisionWeek = {
  week_start: string; // YYYY-MM-DD
  avg_revisions: number;
  approved_count: number;
};

export type PlatformStatusRow = {
  platform: string;
  status: string;
  count: number;
};

export type FailingCheck = {
  check_name: string;
  fail_count: number;
};

export type Tier2Block = {
  available: boolean;
  first_pass_rate: number | null;
  auto_caught_count: number | null;
  cost_per_approved_post: number | null;
  top_failing_checks: FailingCheck[];
};

export type MetricsSummaryOut = {
  scope: MetricScope;
  generated_at: string;
  kpis: KpiBlock;
  funnel: FunnelStage[];
  revisions_over_time: RevisionWeek[];
  by_platform: PlatformStatusRow[];
  tier2: Tier2Block;
};
