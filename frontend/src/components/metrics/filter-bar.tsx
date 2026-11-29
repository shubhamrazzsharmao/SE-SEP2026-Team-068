/**
 * FilterBar — date range shortcuts + optional brand filter.
 * Server-side navigation: changes push URL search params.
 */
"use client";

import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { DATE_RANGE_OPTIONS } from "@/lib/metrics-config";

type Props = {
  brands?: { id: number; name: string }[];
  showBrandFilter?: boolean;
};

export function FilterBar({ brands, showBrandFilter = false }: Props) {
  const router = useRouter();
  const pathname = usePathname();
  const sp = useSearchParams();

  function navigate(params: Record<string, string | undefined>) {
    const next = new URLSearchParams(sp.toString());
    for (const [k, v] of Object.entries(params)) {
      if (v === undefined) next.delete(k);
      else next.set(k, v);
    }
    // Keep tab=metrics if present
    router.push(`${pathname}?${next.toString()}`);
  }

  const activeDays = Number(sp.get("days") ?? 30);

  return (
    <div className="flex flex-wrap items-center gap-3">
      <nav className="flex flex-wrap gap-1" aria-label="Date range">
        {DATE_RANGE_OPTIONS.map((opt) => (
          <button
            key={opt.days}
            type="button"
            onClick={() => navigate({ days: String(opt.days), from: undefined, to: undefined })}
            className={`rounded-full px-3 py-1 text-xs font-semibold transition-colors ${
              activeDays === opt.days
                ? "bg-ink text-white"
                : "bg-paper text-muted hover:text-ink"
            }`}
          >
            {opt.label}
          </button>
        ))}
      </nav>

      {showBrandFilter && brands && brands.length > 0 && (
        <select
          className="rounded-xl border border-line bg-white px-3 py-1.5 text-xs font-semibold text-ink focus:outline-none focus:ring-2 focus:ring-brand"
          value={sp.get("brand_id") ?? ""}
          onChange={(e) =>
            navigate({ brand_id: e.target.value || undefined })
          }
          aria-label="Filter by brand"
        >
          <option value="">All brands</option>
          {brands.map((b) => (
            <option key={b.id} value={String(b.id)}>
              {b.name}
            </option>
          ))}
        </select>
      )}
    </div>
  );
}
