import Link from "next/link";
import PlayerSearch from "@/components/PlayerSearch";
import { players } from "@/lib/players";

// Headline numbers from unrivaled_role/ (see its README). They're fixed results of the
// analysis, so they live here as text rather than being recomputed in the browser.
const HEADLINES = [
  {
    value: "+1.6 pts",
    label: "more growth in share of the salary cap than similar players, the season after Unrivaled",
  },
  {
    value: "≈ 0",
    label: "clear change in minutes or starts once players are compared from the same starting role",
  },
  {
    value: "+28 pts",
    label: "more growth in starts the year before 2026 newcomers joined: Unrivaled picks rising players",
  },
];

export default function Home() {
  return (
    <div className="space-y-10">
      <section>
        <h1 className="text-3xl font-semibold tracking-tight">
          Does playing in Unrivaled change a WNBA career?
        </h1>
        <p className="mt-3 max-w-2xl text-neutral-600">
          Look up any of the {players.length} players from Unrivaled&apos;s first two seasons and compare her WNBA
          season before and after each winter: minutes, starts, production and salary.
        </p>
        <dl className="mt-6 grid gap-4 sm:grid-cols-3">
          {HEADLINES.map((h) => (
            <div key={h.value} className="rounded-lg border border-neutral-200 p-4">
              <dt className="text-2xl font-semibold tabular-nums">{h.value}</dt>
              <dd className="mt-1 text-sm text-neutral-600">{h.label}</dd>
            </div>
          ))}
        </dl>
        <p className="mt-3 text-sm">
          <Link href="/findings" className="underline">
            How these were measured, and what they don&apos;t show →
          </Link>
        </p>
      </section>

      <section>
        <h2 className="mb-3 text-lg font-semibold">Players</h2>
        <PlayerSearch players={players} />
      </section>
    </div>
  );
}
