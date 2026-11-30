import Link from "next/link";
import { getMetricsSummary } from "@/lib/api/metrics";
import { getDashboardCounts, listBrands, listCampaigns } from "@/lib/api/queries";
import { PageHeader, Card } from "@/components/ui/layout";
import { MetricsDashboard } from "@/components/metrics/metrics-dashboard";
import { FilterBar } from "@/components/metrics/filter-bar";

export default async function MetricsOverviewPage({
  searchParams,
}: {
  searchParams: Promise<{ days?: string; brand_id?: string }>;
}) {
  const sp = await searchParams;
  const days = Number(sp.days ?? 30);
  const brandId = sp.brand_id ? Number(sp.brand_id) : undefined;

  const [brands, campaigns, dashboardCounts] = await Promise.all([
    listBrands(),
    listCampaigns(),
    getDashboardCounts(),
  ]);

  let data;
  let error: string | null = null;
  try {
    data = await getMetricsSummary({
      scope: "overview",
      brand_id: brandId,
      days,
    });
  } catch (e) {
    error = e instanceof Error ? e.message : "Failed to load metrics.";
  }

  const countsByCampaign = new Map(
    dashboardCounts.campaigns.map((c) => [c.campaign_id, c.counts])
  );

  const campaignRows = campaigns.filter((c) =>
    brandId ? c.brand_id === brandId : true
  );

  return (
    <div className="mx-auto max-w-6xl space-y-6">
      <PageHeader
        title="Metrics overview"
        description="Approval progress and revision metrics across all your campaigns."
      />

      <FilterBar
        brands={brands.map((b) => ({ id: b.id, name: b.name }))}
        showBrandFilter
      />

      {error ? (
        <div className="rounded-3xl border border-red-200 bg-red-50 p-6 text-sm text-red-700">
          <p className="font-semibold">Could not load metrics</p>
          <p className="mt-1">{error}</p>
          <Link
            href={`/metrics?days=${days}${brandId ? `&brand_id=${brandId}` : ""}`}
            className="mt-3 inline-block text-xs font-semibold underline"
          >
            Retry
          </Link>
        </div>
      ) : data ? (
        <>
          <MetricsDashboard data={data} />

          <Card title="Campaigns">
            {campaignRows.length === 0 ? (
              <p className="text-sm text-muted">No campaigns found.</p>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-line text-left text-xs font-semibold uppercase tracking-wide text-muted">
                      <th className="pb-3 pr-4">Brand</th>
                      <th className="pb-3 pr-4">Campaign</th>
                      <th className="pb-3 pr-4 text-right">Posts</th>
                      <th className="pb-3 pr-4 text-right">Approved</th>
                      <th className="pb-3 text-right">Progress</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-line">
                    {campaignRows.map((c) => {
                      const counts = countsByCampaign.get(c.id);
                      const total = counts
                        ? counts.draft + counts.pending_review + counts.approved + counts.rejected
                        : 0;
                      const approved = counts?.approved ?? 0;
                      const pct = total > 0 ? Math.round((approved / total) * 100) : 0;
                      return (
                        <tr key={c.id} className="hover:bg-paper/50">
                          <td className="py-3 pr-4 text-muted">{c.brand_name}</td>
                          <td className="py-3 pr-4">
                            <Link
                              href={`/campaigns/${c.id}`}
                              className="font-medium text-ink underline-offset-2 hover:underline"
                            >
                              {c.name}
                            </Link>
                          </td>
                          <td className="py-3 pr-4 text-right">{total}</td>
                          <td className="py-3 pr-4 text-right">{approved}</td>
                          <td className="py-3 text-right">
                            <div className="inline-flex items-center gap-2">
                              <div className="h-2 w-20 overflow-hidden rounded-full bg-paper-hero">
                                <div
                                  className="h-full rounded-full bg-brand transition-all"
                                  style={{ width: `${pct}%` }}
                                />
                              </div>
                              <span className="text-xs text-muted">{pct}%</span>
                            </div>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </Card>
        </>
      ) : null}
    </div>
  );
}
