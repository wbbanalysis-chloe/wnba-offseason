# Unrivaled → WNBA (web app)

A small site where anyone can look up a player from Unrivaled's first two seasons and see her WNBA season before and after each Unrivaled winter: share of team minutes, share of games started, Game Score per 40 and share of the salary cap. A Findings page summarizes the two Unrivaled analyses in this repository.

**Stack:** Next.js 16 (App Router) + TypeScript + Tailwind CSS 4, charts with Recharts. Every page is pre-built as static HTML, so there's no server or database.

## How it fits together

```
unrivaled_3on3/unrivaled_wnba_stats_2024-2026.csv ─┐
unrivaled_role/role_table.csv ─────────────────────┼─ unrivaled_role/export_web_data.py ─→ web/src/data/unrivaled_players.json
                                                   ┘
web/src/data/unrivaled_players.json ─→ the pages in web/src/app/
```

The app only displays numbers from the JSON; it computes none. To refresh the data after the analysis changes, run from the repo root:

```
python unrivaled_role/export_web_data.py
```

| Path | What it is |
|---|---|
| `src/app/page.tsx` | Home: headline findings and the player search |
| `src/components/PlayerSearch.tsx` | Search box and season filter (a Client Component, because it reacts to typing) |
| `src/app/players/[slug]/page.tsx` | One page per player, built ahead of time from the JSON |
| `src/components/BeforeAfterBars.tsx` | The before/after bar chart, one per stat |
| `src/app/findings/page.tsx` | Summary of both analyses, with their charts (`public/figures/`) |
| `src/lib/players.ts` | Data types and number formatting |

## Run it locally

Needs Node.js 20 or newer.

```
cd web
npm install
npm run dev     # http://localhost:3000
npm run build   # the production build Vercel runs
npm run lint
```

## Deploy (Vercel)

In Vercel: **Add New → Project**, import `wbbanalysis-chloe/wnba-offseason`, and set **Root Directory** to `web`. The defaults (framework Next.js, `npm run build`) are right. After that, every merge to `main` redeploys.
