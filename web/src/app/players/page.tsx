import type { Metadata } from "next";
import Link from "next/link";
import PlayerSearch from "@/components/PlayerSearch";
import { players } from "@/lib/players";

export const metadata: Metadata = { title: "Unrivaled player lookup · Chloe Barroukh" };

export default function PlayersPage() {
  return (
    <div className="space-y-6">
      <header className="space-y-3">
        <p className="text-xs font-medium uppercase tracking-wide text-neutral-500">Unrivaled player lookup</p>
        <h1 className="text-3xl font-semibold tracking-tight">Every Unrivaled player, before and after</h1>
        <p className="max-w-2xl text-neutral-600">
          Pick any of the {players.length} players from Unrivaled&apos;s first two seasons to see her WNBA minutes,
          starts, production and salary in the season before and after each winter. Part of{" "}
          <Link href="/unrivaled-pay-role" className="underline">
            Unrivaled and the next WNBA contract
          </Link>
          .
        </p>
      </header>
      <PlayerSearch players={players} />
    </div>
  );
}
