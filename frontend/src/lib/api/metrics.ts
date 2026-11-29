import "server-only";
import { cache } from "react";
import { api } from "@/lib/api/client";
import { USE_FIXTURES, DEFAULT_RANGE_DAYS } from "@/lib/metrics-config";
import type { MetricsSummaryOut } from "@/types/metrics";

function isoDate(d: Date) {
  return d.toISOString().slice(0, 10);
}

export type MetricsParams = {
  scope: "campaign" | "overview";
  campaign_id?: number;
  brand_id?: number;
  days?: number;
  from?: string; // YYYY-MM-DD
  to?: string;   // YYYY-MM-DD
};

async function loadFixture(empty = false): Promise<MetricsSummaryOut> {
  if (process.env.NODE_ENV !== "development") {
    throw new Error(
      "METRICS_USE_FIXTURES is only available in development. Set NEXT_PUBLIC_METRICS_USE_FIXTURES=false in production."
    );
  }
  const name = empty ? "metrics-empty" : "metrics-realistic";
  const mod = await import(`@/mocks/${name}.json`);
  return mod.default as MetricsSummaryOut;
}

export const getMetricsSummary = cache(async (params: MetricsParams): Promise<MetricsSummaryOut> => {
  if (USE_FIXTURES) {
    return loadFixture(false);
  }

  const days = params.days ?? DEFAULT_RANGE_DAYS;
  const now = new Date();
  const to = params.to ?? isoDate(now);
  const from = params.from ?? isoDate(
    new Date(now.getTime() - days * 24 * 60 * 60 * 1000)
  );

  const qs = new URLSearchParams({
    scope: params.scope,
    from,
    to,
  });
  if (params.campaign_id != null) qs.set("campaign_id", String(params.campaign_id));
  if (params.brand_id != null) qs.set("brand_id", String(params.brand_id));

  return api<MetricsSummaryOut>(`/metrics/summary?${qs}`);
});
