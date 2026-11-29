"use client";

import type { RevisionWeek } from "@/types/metrics";
import { ChartEmpty, ChartSkeleton } from "./chart-shell";

type Props = {
  data: RevisionWeek[];
  loading?: boolean;
};

function formatWeek(iso: string) {
  return new Date(`${iso}T00:00:00Z`).toLocaleDateString("en", {
    month: "short",
    day: "numeric",
    timeZone: "UTC",
  });
}

export function RevisionsChart({ data, loading = false }: Props) {
  if (loading) return <ChartSkeleton />;
  if (data.length === 0) {
    return <ChartEmpty message="No approved posts yet — revision trend will appear here." />;
  }

  const width = 480;
  const height = 200;
  const padL = 36;
  const padR = 16;
  const padT = 16;
  const padB = 28;
  const plotW = width - padL - padR;
  const plotH = height - padT - padB;

  const maxVal = Math.max(1, ...data.map((d) => d.avg_revisions));
  const yMax = Math.ceil(maxVal * 10) / 10;

  const xFor = (i: number) =>
    data.length === 1 ? padL + plotW / 2 : padL + (i / (data.length - 1)) * plotW;
  const yFor = (v: number) => padT + plotH - (v / yMax) * plotH;

  const points = data.map((d, i) => ({
    x: xFor(i),
    y: yFor(d.avg_revisions),
    label: formatWeek(d.week_start),
    val: d.avg_revisions,
    approved: d.approved_count,
  }));

  const pathD = points
    .map((p, i) => `${i === 0 ? "M" : "L"} ${p.x.toFixed(1)} ${p.y.toFixed(1)}`)
    .join(" ");

  const yTicks = [0, yMax / 2, yMax];

  return (
    <div
      role="img"
      aria-label={`Weekly revision requests over ${data.length} weeks`}
    >
      <p className="sr-only">
        {data
          .map(
            (w) =>
              `Week of ${w.week_start}: ${w.avg_revisions.toFixed(2)} avg revisions, ${w.approved_count} approved`
          )
          .join(". ")}
      </p>
      <svg
        viewBox={`0 0 ${width} ${height}`}
        className="h-[200px] w-full overflow-visible"
        aria-hidden
      >
        {yTicks.map((t) => {
          const y = yFor(t);
          return (
            <g key={t}>
              <line
                x1={padL}
                x2={width - padR}
                y1={y}
                y2={y}
                stroke="var(--border)"
                strokeDasharray="3 3"
              />
              <text
                x={padL - 6}
                y={y + 4}
                textAnchor="end"
                fontSize={10}
                fill="var(--muted-foreground)"
              >
                {t.toFixed(1)}
              </text>
            </g>
          );
        })}

        <path
          d={pathD}
          fill="none"
          stroke="var(--chart-3)"
          strokeWidth={2.5}
          strokeLinecap="round"
          strokeLinejoin="round"
        />

        {points.map((p, i) => {
          const showLabel =
            data.length <= 6 || i === 0 || i === data.length - 1 || i % 2 === 0;
          return (
            <g key={p.label + i}>
              <circle cx={p.x} cy={p.y} r={4} fill="var(--chart-3)">
                <title>
                  {`${p.label}: ${p.val.toFixed(2)} avg revisions (${p.approved} approved)`}
                </title>
              </circle>
              {showLabel && (
                <text
                  x={p.x}
                  y={height - 6}
                  textAnchor="middle"
                  fontSize={10}
                  fill="var(--muted-foreground)"
                >
                  {p.label}
                </text>
              )}
            </g>
          );
        })}
      </svg>
    </div>
  );
}
