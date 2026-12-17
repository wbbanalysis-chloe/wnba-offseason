"use client";

// Search box + filters for the player list. A Client Component because it reacts to
// typing; the list itself comes in as props from the server-rendered home page.
import Link from "next/link";
import { useMemo, useState } from "react";
import type { Player } from "@/lib/players";
import { pct } from "@/lib/players";

type Props = { players: Player[] };

// Accent-insensitive matching, so "azura" finds "Azurá Stevens".
const fold = (s: string) => s.normalize("NFKD").replace(/[̀-ͯ]/g, "").toLowerCase();

export default function PlayerSearch({ players }: Props) {
  const [query, setQuery] = useState("");
  const [season, setSeason] = useState<"all" | "2025" | "2026">("all");

  const shown = useMemo(() => {
    const q = fold(query.trim());
    return players.filter(
      (p) =>
        (q === "" || fold(p.name).includes(q)) &&
        (season === "all" || p.seasons.some((s) => String(s.unrivaledSeason) === season)),
    );
  }, [players, query, season]);

  return (
    <div>
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
        <label className="flex-1">
          <span className="sr-only">Search players</span>
          <input
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search a player, e.g. Paige Bueckers"
            className="w-full rounded-md border border-neutral-300 px-3 py-2 text-sm outline-none focus:border-neutral-500"
          />
        </label>
        <div className="flex gap-1 text-sm" role="group" aria-label="Unrivaled season">
          {(["all", "2025", "2026"] as const).map((s) => (
            <button
              key={s}
              onClick={() => setSeason(s)}
              aria-pressed={season === s}
              className={`rounded-md px-3 py-2 ${
                season === s ? "bg-neutral-900 text-white" : "text-neutral-600 hover:bg-neutral-100"
              }`}
            >
              {s === "all" ? "Both seasons" : s}
            </button>
          ))}
        </div>
      </div>

      <p className="mt-3 text-xs text-neutral-500">
        {shown.length} of {players.length} players · salary = share of that season&apos;s WNBA salary cap
      </p>

      <ul className="mt-3 divide-y divide-neutral-200 border-y border-neutral-200">
        {shown.map((p) => {
          // Most recent Unrivaled season that has a WNBA season on both sides.
          const latest = [...p.seasons].reverse().find((s) => s.wnbaBefore && s.wnbaAfter);
          return (
            <li key={p.slug}>
              <Link
                href={`/players/${p.slug}`}
                className="flex items-center justify-between gap-4 px-1 py-3 hover:bg-neutral-50"
              >
                <div>
                  <div className="font-medium">{p.name}</div>
                  <div className="text-xs text-neutral-500">
                    {p.position ?? "Position n/a"} · Unrivaled{" "}
                    {p.seasons.map((s) => s.unrivaledSeason).join(" & ")}
                  </div>
                </div>
                {latest && (
                  <div className="text-right text-xs tabular-nums text-neutral-600">
                    Salary {latest.wnbaBefore!.season}→{latest.wnbaAfter!.season}
                    <div className="text-sm text-neutral-900">
                      {pct(latest.wnbaBefore!.capShare)} → {pct(latest.wnbaAfter!.capShare)}
                    </div>
                  </div>
                )}
              </Link>
            </li>
          );
        })}
      </ul>
      {shown.length === 0 && <p className="py-6 text-sm text-neutral-500">No Unrivaled player matches.</p>}
    </div>
  );
}
