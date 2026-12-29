"use client";

// One small chart: a stat in the WNBA season before the winter (gray) vs the season
// after (blue). Each stat gets its own chart and its own scale, because minutes share,
// starts and salary aren't on comparable scales (no shared or dual axis).
import { fixed, pct } from "@/lib/players";
import { Bar, BarChart, Cell, LabelList, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

type Props = {
  title: string;
  note?: string;
  before: { season: number; value: number | null };
  after: { season: number; value: number | null };
  // A name, not a function: Server Components can only pass plain data to this Client Component.
  format: "percent" | "percent0" | "decimal";
};

const FORMATTERS = {
  percent: (v: number | null) => pct(v),
  percent0: (v: number | null) => pct(v, 0),
  decimal: (v: number | null) => fixed(v),
};

const COLORS = { before: "#9a9a9a", after: "#257de0" };

export default function BeforeAfterBars({ title, note, before, after, format: formatName }: Props) {
  const format = FORMATTERS[formatName];
  const data = [
    { key: "before", label: `${before.season}`, value: before.value },
    { key: "after", label: `${after.season}`, value: after.value },
  ];
  const max = Math.max(before.value ?? 0, after.value ?? 0);

  return (
    <figure className="rounded-lg border border-neutral-200 p-3">
      <figcaption className="text-sm font-medium">{title}</figcaption>
      {note && <p className="text-xs text-neutral-500">{note}</p>}
      <div className="mt-2 h-36">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} margin={{ top: 18, right: 4, bottom: 0, left: 4 }} barCategoryGap="30%">
            <XAxis dataKey="label" tickLine={false} axisLine={{ stroke: "#d4d4d4" }} fontSize={12} />
            {/* Hidden y-axis: it fixes the scale at zero so bar heights are honest. */}
            <YAxis hide domain={[0, max === 0 ? 1 : max * 1.15]} />
            <Tooltip
              cursor={{ fill: "#f5f5f5" }}
              formatter={(v) => [format(typeof v === "number" ? v : null), title]}
              labelFormatter={(l) => `WNBA ${l}`}
            />
            <Bar dataKey="value" radius={[4, 4, 0, 0]} isAnimationActive={false}>
              {data.map((d) => (
                <Cell key={d.key} fill={COLORS[d.key as "before" | "after"]} />
              ))}
              <LabelList
                dataKey="value"
                position="top"
                fontSize={12}
                fill="#191919"
                formatter={(v) => format(typeof v === "number" ? v : null)}
              />
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </figure>
  );
}
