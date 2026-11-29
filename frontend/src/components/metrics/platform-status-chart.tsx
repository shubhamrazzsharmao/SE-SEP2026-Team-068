"use client";

import {
  CONTENT_STATUS_COLOR,
  CONTENT_STATUS_LABEL,
  PLATFORM_LABEL,
} from "@/lib/metrics-config";
import type { PlatformStatusRow } from "@/types/metrics";
import { ChartEmpty, ChartSkeleton } from "./chart-shell";

type Props = {
  data: PlatformStatusRow[];
  loading?: boolean;
};

const STATUSES = ["draft", "pending_review", "approved", "rejected"];

export function PlatformStatusChart({ data, loading = false }: Props) {
  if (loading) return <ChartSkeleton />;
  if (data.length === 0) {
    return <ChartEmpty message="No posts yet in this period." />;
  }

  const pivot: Record<string, Record<string, number>> = {};
  for (const row of data) {
    if (!pivot[row.platform]) pivot[row.platform] = {};
    pivot[row.platform][row.status] = row.count;
  }

  const platforms = Object.entries(pivot).map(([platform, counts]) => {
    const total = Object.values(counts).reduce((a, b) => a + b, 0);
    return { platform, label: PLATFORM_LABEL[platform] ?? platform, counts, total };
  });

  const maxTotal = Math.max(1, ...platforms.map((p) => p.total));
  const activeStatuses = STATUSES.filter((s) => data.some((r) => r.status === s));

  const summary = platforms
    .map(
      (p) =>
        `${p.label}: ${Object.entries(p.counts)
          .map(([s, n]) => `${CONTENT_STATUS_LABEL[s] ?? s} ${n}`)
          .join(", ")}`
    )
    .join("; ");

  return (
    <div role="img" aria-label={`Posts by platform and status: ${summary}`}>
      <p className="sr-only">{summary}</p>
      <div className="space-y-3 py-1" aria-hidden>
        {platforms.map((p) => (
          <div key={p.platform} className="space-y-1">
            <div className="flex items-center justify-between text-xs">
              <span className="font-semibold text-ink">{p.label}</span>
              <span className="text-muted">{p.total} posts</span>
            </div>
            <div className="flex h-6 w-full overflow-hidden rounded-lg bg-paper-hero">
              {activeStatuses.map((status) => {
                const count = p.counts[status] ?? 0;
                if (count === 0) return null;
                const widthPct = (count / maxTotal) * 100;
                const label = CONTENT_STATUS_LABEL[status] ?? status;
                return (
                  <div
                    key={status}
                    title={`${p.label} · ${label}: ${count}`}
                    className="h-full transition-all"
                    style={{
                      width: `${widthPct}%`,
                      backgroundColor: CONTENT_STATUS_COLOR[status] ?? "var(--chart-1)",
                    }}
                  />
                );
              })}
            </div>
          </div>
        ))}

        <div className="flex flex-wrap gap-4 pt-2 text-xs text-muted">
          {activeStatuses.map((status) => (
            <span key={status} className="inline-flex items-center gap-1.5">
              <span
                className="inline-block h-2.5 w-2.5 rounded-sm"
                style={{ backgroundColor: CONTENT_STATUS_COLOR[status] ?? "var(--chart-1)" }}
              />
              {CONTENT_STATUS_LABEL[status] ?? status}
            </span>
          ))}
        </div>
      </div>
    </div>
  );
}
