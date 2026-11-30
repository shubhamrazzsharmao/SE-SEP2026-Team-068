/**
 * KpiCard — a single metric card matching the existing Card/visual language.
 * Accepts a label, formatted value, optional subtext, and optional tooltip.
 */
import { LuInfo } from "react-icons/lu";

type Props = {
  label: string;
  value: string | number;
  subtext?: string;
  tooltip?: string;
  loading?: boolean;
};

export function KpiCard({ label, value, subtext, tooltip, loading = false }: Props) {
  if (loading) {
    return (
      <div className="rounded-3xl border border-line bg-white p-6 animate-pulse">
        <div className="mb-2 h-4 w-28 rounded bg-paper-hero" />
        <div className="h-8 w-20 rounded bg-paper-hero" />
      </div>
    );
  }

  return (
    <section className="rounded-3xl border border-line bg-white p-6">
      <div className="mb-1 flex items-center gap-1.5">
        <span className="text-xs font-semibold uppercase tracking-wide text-muted">{label}</span>
        {tooltip && (
          <span
            className="group relative cursor-default"
            aria-label={tooltip}
            tabIndex={0}
            role="img"
          >
            <LuInfo size={13} className="text-muted/60" />
            <span
              className="pointer-events-none absolute bottom-full left-1/2 z-10 mb-1 w-56 -translate-x-1/2 rounded-xl border border-line bg-white px-3 py-2 text-xs text-muted opacity-0 shadow-xl transition-opacity group-hover:opacity-100 group-focus:opacity-100"
              role="tooltip"
            >
              {tooltip}
            </span>
          </span>
        )}
      </div>
      <p className="text-3xl font-bold tracking-tight text-ink">{value}</p>
      {subtext && <p className="mt-1 text-xs text-muted">{subtext}</p>}
    </section>
  );
}

export function KpiCardError({ label }: { label: string }) {
  return (
    <section className="rounded-3xl border border-line bg-white p-6">
      <p className="text-xs font-semibold uppercase tracking-wide text-muted">{label}</p>
      <p className="mt-2 text-sm text-muted">—</p>
    </section>
  );
}
