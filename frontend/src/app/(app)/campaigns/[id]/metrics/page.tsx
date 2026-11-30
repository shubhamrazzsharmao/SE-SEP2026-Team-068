import Link from "next/link";
import { notFound } from "next/navigation";
import { getCampaign } from "@/lib/api/queries";
import { getMetricsSummary } from "@/lib/api/metrics";
import { BackendError } from "@/lib/api/client";
import { PageHeader } from "@/components/ui/layout";
import { MetricsDashboard } from "@/components/metrics/metrics-dashboard";

export default async function CampaignMetricsPage({
  params,
  searchParams,
}: {
  params: Promise<{ id: string }>;
  searchParams: Promise<{ days?: string }>;
}) {
  const [{ id }, sp] = await Promise.all([params, searchParams]);
  const days = Number(sp.days ?? 30);

  const campaign = await getCampaign(id);

  let data;
  let error: string | null = null;
  try {
    data = await getMetricsSummary({
      scope: "campaign",
      campaign_id: Number(id),
      days,
    });
  } catch (e) {
    if (e instanceof BackendError && e.status === 403) notFound();
    error = e instanceof Error ? e.message : "Failed to load metrics.";
  }

  return (
    <div className="mx-auto max-w-6xl space-y-6">
      <PageHeader
        back={{ href: `/campaigns/${id}`, label: campaign.name }}
        eyebrow={campaign.brand_name}
        title="Metrics"
        description="Approval progress and revision cycle evidence."
        actions={
          <nav className="flex gap-1" aria-label="Campaign sections">
            <Link
              href={`/campaigns/${id}`}
              className="rounded-xl border border-line bg-white px-4 py-2 text-sm font-semibold text-muted transition-colors hover:border-ink/30 hover:text-ink"
            >
              Content
            </Link>
            <span
              className="rounded-xl border border-ink bg-ink px-4 py-2 text-sm font-semibold text-white"
              aria-current="page"
            >
              Metrics
            </span>
          </nav>
        }
      />

      {/* Filter bar — date range */}
      <div className="flex flex-wrap gap-1" role="group" aria-label="Date range">
        {[7, 30, 90].map((d) => (
          <Link
            key={d}
            href={`/campaigns/${id}/metrics?days=${d}`}
            className={`rounded-full px-3 py-1 text-xs font-semibold transition-colors ${
              days === d ? "bg-ink text-white" : "bg-paper text-muted hover:text-ink"
            }`}
          >
            Last {d} days
          </Link>
        ))}
      </div>

      {error ? (
        <div className="rounded-3xl border border-red-200 bg-red-50 p-6 text-sm text-red-700">
          <p className="font-semibold">Could not load metrics</p>
          <p className="mt-1">{error}</p>
          <Link
            href={`/campaigns/${id}/metrics?days=${days}`}
            className="mt-3 inline-block text-xs font-semibold underline"
          >
            Retry
          </Link>
        </div>
      ) : data ? (
        <MetricsDashboard data={data} />
      ) : null}
    </div>
  );
}
