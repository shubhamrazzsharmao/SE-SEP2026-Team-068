"use client";

import { FUNNEL_STAGE_LABEL } from "@/lib/metrics-config";
import type { FunnelStage } from "@/types/metrics";
import { ChartEmpty, ChartSkeleton } from "./chart-shell";

const COLORS = ["var(--chart-1)", "var(--chart-2)", "var(--chart-3)"];

type Props = {
  data: FunnelStage[];
  loading?: boolean;
};

export function FunnelChart({ data, loading = false }: Props) {
  if (loading) return <ChartSkeleton />;

  const total = data[0]?.count ?? 0;
  if (total === 0) {
    return <ChartEmpty message="No posts yet in this period." />;
  }

  const chartData = data.map((s, i) => ({
    stage: FUNNEL_STAGE_LABEL[s.stage] ?? s.stage,
    count: s.count,
    pct: total > 0 ? Math.round((s.count / total) * 100) : 0,
    color: COLORS[i] ?? "var(--chart-1)",
  }));

  return (
    <div
      role="img"
      aria-label={`Progress funnel: ${chartData.map((d) => `${d.stage} ${d.count} (${d.pct}%)`).join(", ")}`}
    >
      <p className="sr-only">
        {chartData.map((d) => `${d.stage}: ${d.count} (${d.pct}%)`).join(", ")}
      </p>
      <div className="space-y-3 py-2" aria-hidden>
        {chartData.map((d) => (
          <div key={d.stage} className="space-y-1">
            <div className="flex items-center justify-between text-xs">
              <span className="font-semibold text-ink">{d.stage}</span>
              <span className="text-muted">
                {d.count} ({d.pct}%)
              </span>
            </div>
            <div className="h-7 w-full overflow-hidden rounded-lg bg-paper-hero">
              <div
                className="h-full rounded-lg transition-all"
                style={{ width: `${d.pct}%`, backgroundColor: d.color }}
              />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
