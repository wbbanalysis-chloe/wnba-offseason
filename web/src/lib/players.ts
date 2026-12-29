// Types and helpers for the player data the app shows.
// The data itself is exported by unrivaled_role/export_web_data.py; the app only
// displays it and never computes stats of its own.
import data from "@/data/unrivaled_players.json";

export type WnbaSeason = {
  season: number;
  games: number;
  minutes: number | null;
  gameScorePer40: number | null;
  minutesShare: number | null; // share of team minutes, 0-1
  startsShare: number | null; // share of team games started, 0-1
  capHit: number | null; // dollars
  capShare: number | null; // share of that season's salary cap, 0-1
};

export type UnrivaledSeason = {
  unrivaledSeason: number;
  team: string | null;
  unrivaled: {
    games: number;
    minutesPerGame: number | null;
    pointsPerGame: number | null;
    reboundsPerGame: number | null;
    assistsPerGame: number | null;
  };
  wnbaBefore: WnbaSeason | null;
  wnbaAfter: WnbaSeason | null;
};

export type Player = {
  slug: string;
  name: string;
  position: string | null;
  seasons: UnrivaledSeason[];
};

export const players: Player[] = data.players as Player[];

export function getPlayer(slug: string): Player | undefined {
  return players.find((p) => p.slug === slug);
}

export function pct(value: number | null | undefined, digits = 1): string {
  return value == null ? "–" : `${(value * 100).toFixed(digits)}%`;
}

export function dollars(value: number | null | undefined): string {
  return value == null ? "–" : `$${Math.round(value).toLocaleString("en-US")}`;
}

export function fixed(value: number | null | undefined, digits = 1): string {
  return value == null ? "–" : value.toFixed(digits);
}
