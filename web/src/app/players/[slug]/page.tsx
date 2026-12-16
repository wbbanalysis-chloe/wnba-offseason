import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import BeforeAfterBars from "@/components/BeforeAfterBars";
import { dollars, fixed, getPlayer, players } from "@/lib/players";
import type { UnrivaledSeason } from "@/lib/players";

// Every player page is built ahead of time: the list of players is fixed in the JSON.
export function generateStaticParams() {
  return players.map((p) => ({ slug: p.slug }));
}

export async function generateMetadata(props: PageProps<"/players/[slug]">): Promise<Metadata> {
  const { slug } = await props.params;
  const player = getPlayer(slug);
  return { title: player ? `${player.name} · Unrivaled player lookup` : "Player not found" };
}

function Stat({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <div className="text-lg font-semibold tabular-nums">{value}</div>
      <div className="text-xs text-neutral-500">{label}</div>
    </div>
  );
}

function SeasonSection({ s }: { s: UnrivaledSeason }) {
  const { wnbaBefore: b, wnbaAfter: a, unrivaled: u } = s;
  return (
    <section className="space-y-4">
      <h2 className="text-lg font-semibold">
        Unrivaled {s.unrivaledSeason}
        {s.team && <span className="font-normal text-neutral-500"> · {s.team}</span>}
      </h2>

      <div className="grid grid-cols-3 gap-4 rounded-lg bg-neutral-50 p-4 sm:grid-cols-5">
        <Stat label="games" value={String(u.games)} />
        <Stat label="minutes / game" value={fixed(u.minutesPerGame)} />
        <Stat label="points / game" value={fixed(u.pointsPerGame)} />
        <Stat label="rebounds / game" value={fixed(u.reboundsPerGame)} />
        <Stat label="assists / game" value={fixed(u.assistsPerGame)} />
      </div>

      {b && a ? (
        <>
          <p className="text-sm text-neutral-600">
            Her WNBA season before this winter ({b.season}, <span className="text-[#7a7a7a]">gray</span>) and
            after it ({a.season}, <span className="text-[#257de0]">blue</span>):
          </p>
          <div className="grid gap-3 sm:grid-cols-2">
            <BeforeAfterBars
              title="Share of team minutes"
              before={{ season: b.season, value: b.minutesShare }}
              after={{ season: a.season, value: a.minutesShare }}
              format="percent"
            />
            <BeforeAfterBars
              title="Share of team games started"
              before={{ season: b.season, value: b.startsShare }}
              after={{ season: a.season, value: a.startsShare }}
              format="percent0"
            />
            <BeforeAfterBars
              title="Game Score per 40 minutes"
              note="A one-number box score summary (Hollinger), per 40 minutes"
              before={{ season: b.season, value: b.gameScorePer40 }}
              after={{ season: a.season, value: a.gameScorePer40 }}
              format="decimal"
            />
            <BeforeAfterBars
              title="Share of the salary cap"
              note={`Cap hit ${dollars(b.capHit)} → ${dollars(a.capHit)}. The cap grew from $1.5M to $7M in 2026.`}
              before={{ season: b.season, value: b.capShare }}
              after={{ season: a.season, value: a.capShare }}
              format="percent"
            />
          </div>
          <p className="text-xs text-neutral-500">
            Games played: {b.games} in {b.season}, {a.games} in {a.season}. Shares count only the games she
            was on the roster.
          </p>
        </>
      ) : (
        <p className="text-sm text-neutral-600">
          {b
            ? `She didn't play in the WNBA in ${s.unrivaledSeason}, so there's no "after" season to compare.`
            : `She didn't play in the WNBA in ${s.unrivaledSeason - 1}, so there's no "before" season to compare.`}
        </p>
      )}
    </section>
  );
}

export default async function PlayerPage(props: PageProps<"/players/[slug]">) {
  const { slug } = await props.params;
  const player = getPlayer(slug);
  if (!player) notFound();

  return (
    <div className="space-y-10">
      <div>
        <Link href="/players" className="text-sm text-neutral-500 hover:text-neutral-900">
          ← All players
        </Link>
        <h1 className="mt-2 text-3xl font-semibold tracking-tight">{player.name}</h1>
        <p className="text-neutral-600">
          {player.position ?? "Position n/a"} · Unrivaled {player.seasons.map((s) => s.unrivaledSeason).join(" & ")}
        </p>
      </div>
      {player.seasons.map((s) => (
        <SeasonSection key={s.unrivaledSeason} s={s} />
      ))}
      <p className="border-t border-neutral-200 pt-4 text-xs text-neutral-500">
        One player&apos;s before and after can&apos;t show what Unrivaled did for her: contracts, injuries, teammates
        and age all move these numbers. For the comparison with similar players, see{" "}
        <Link href="/unrivaled-pay-role" className="underline">
          Unrivaled and the next WNBA contract
        </Link>
        .
      </p>
    </div>
  );
}
