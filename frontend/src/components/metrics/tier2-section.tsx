/**
 * Tier 2 metrics section — shows graceful placeholder cards when data is unavailable.
 */
import { Card } from "@/components/ui/layout";
import { KpiCard } from "./kpi-card";
import { TIER2_ENABLED } from "@/lib/metrics-config";
import type { Tier2Block } from "@/types/metrics";

const PLACEHOLDER_TEXT =
  "No data yet. Enabled when automatic check data is recorded.";

type Props = {
  tier2: Tier2Block;
};

export function Tier2Section({ tier2 }: Props) {
  if (!TIER2_ENABLED || !tier2.available) {
    return (
      <Card title="Automatic Quality Checks (Tier 2)">
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {["First-pass rate", "Auto-caught", "Cost / approved post", "Top failing checks"].map(
            (label) => (
              <section key={label} className="rounded-3xl border border-dashed border-line bg-white p-6">
                <p className="text-xs font-semibold uppercase tracking-wide text-muted">{label}</p>
                <p className="mt-3 text-sm text-muted">{PLACEHOLDER_TEXT}</p>
              </section>
            )
          )}
        </div>
      </Card>
    );
  }

  const fmt = (v: number | null, suffix = "") =>
    v === null ? "—" : `${(v * 100).toFixed(1)}${suffix}`;

  return (
    <Card title="Automatic Quality Checks (Tier 2)">
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <KpiCard
          label="First-pass rate"
          value={fmt(tier2.first_pass_rate, "%")}
          tooltip="% of content pieces whose first AI attempt passed all automatic checks."
        />
        <KpiCard
          label="Auto-caught"
          value={tier2.auto_caught_count ?? "—"}
          tooltip="Number of versions automatically rejected before reaching a reviewer."
        />
        <KpiCard
          label="Cost / approved post"
          value={tier2.cost_per_approved_post != null ? `$${tier2.cost_per_approved_post.toFixed(4)}` : "—"}
          tooltip="Total AI generation cost divided by the number of approved posts."
        />
        <div className="rounded-3xl border border-line bg-white p-6">
          <p className="text-xs font-semibold uppercase tracking-wide text-muted">Top failing checks</p>
          {tier2.top_failing_checks.length === 0 ? (
            <p className="mt-2 text-sm text-muted">None — all checks are passing.</p>
          ) : (
            <ol className="mt-3 space-y-1 text-sm">
              {tier2.top_failing_checks.slice(0, 5).map((c) => (
                <li key={c.check_name} className="flex justify-between gap-2">
                  <span className="truncate text-ink">{c.check_name}</span>
                  <span className="shrink-0 font-semibold text-muted">{c.fail_count}</span>
                </li>
              ))}
            </ol>
          )}
        </div>
      </div>
    </Card>
  );
}
