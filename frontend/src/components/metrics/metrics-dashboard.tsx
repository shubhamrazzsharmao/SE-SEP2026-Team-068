/**
 * MetricsDashboard — the main composed view, used by both
 * the campaign tab and the overview page.
 */
import { Card } from "@/components/ui/layout";
import { KpiCard } from "./kpi-card";
import { FunnelChart } from "./funnel-chart";
import { RevisionsChart } from "./revisions-chart";
import { PlatformStatusChart } from "./platform-status-chart";
import { Tier2Section } from "./tier2-section";
import type { MetricsSummaryOut } from "@/types/metrics";

function pct(v: number | null) {
  if (v === null) return "—";
  return `${(v * 100).toFixed(1)}%`;
}

function dec(v: number | null, digits = 2) {
  if (v === null) return "—";
  return v.toFixed(digits);
}

function hrs(v: number | null) {
  if (v === null) return "—";
  if (v < 1) return `${Math.round(v * 60)} min`;
  return `${v.toFixed(1)} hr`;
}

type Props = {
  data: MetricsSummaryOut;
};

export function MetricsDashboard({ data }: Props) {
  const { kpis, funnel, revisions_over_time, by_platform, tier2 } = data;

  return (
    <div className="space-y-6">
      {/* KPI cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <KpiCard
          label="Posts generated"
          value={kpis.posts_generated}
          tooltip="Total content pieces created in the selected period (soft-deleted excluded)."
        />
        <KpiCard
          label="Posts approved"
          value={kpis.posts_approved}
          tooltip="Content pieces whose status is 'approved'."
        />
        <KpiCard
          label="Approved without changes"
          value={pct(kpis.approved_without_changes_rate)}
          tooltip="% of approved posts that never received a 'changes requested' review on any version."
        />
        <KpiCard
          label="Avg revision requests"
          value={dec(kpis.avg_revision_requests_per_approved_post)}
          subtext="per approved post"
          tooltip="Average number of 'changes requested' reviews per approved post."
        />
        <KpiCard
          label="Median time to approval"
          value={hrs(kpis.median_hours_to_approval)}
          subtext={kpis.avg_hours_to_approval !== null ? `avg ${hrs(kpis.avg_hours_to_approval)}` : undefined}
          tooltip="From the first version's creation to the approving review. Median is shown; average in subtext."
        />
        <KpiCard
          label="Generation success rate"
          value={pct(kpis.generation_success_rate)}
          tooltip="% of AI generation jobs that finished successfully (not failed)."
        />
        <KpiCard
          label="Avg generation time"
          value={hrs(kpis.avg_generation_seconds !== null ? kpis.avg_generation_seconds / 3600 : null)}
          tooltip="Average wall-clock time from job creation to completion."
        />
      </div>

      {/* Charts row */}
      <div className="grid gap-6 lg:grid-cols-2">
        <Card title="Progress funnel">
          <FunnelChart data={funnel} />
        </Card>
        <Card title="Revision requests over time">
          <RevisionsChart data={revisions_over_time} />
        </Card>
      </div>

      {/* Platform breakdown */}
      <Card title="Posts by platform &amp; status">
        <PlatformStatusChart data={by_platform} />
      </Card>

      {/* Tier 2 */}
      <Tier2Section tier2={tier2} />
    </div>
  );
}
