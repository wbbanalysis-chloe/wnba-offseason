# Portfolio site (web app)

Chloe Barroukh's public portfolio: a home page with a card for each analysis, one page per analysis, and a lookup where anyone can pick a player from Unrivaled's first two seasons and see her WNBA season before and after each Unrivaled winter (share of team minutes, share of games started, Game Score per 40, share of the salary cap).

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
| `src/lib/projects.ts` | The list of analyses on the home page. Add an entry when you add a page |
| `src/app/page.tsx` | Home: intro and one card per analysis |
| `src/components/Article.tsx` | Shared pieces every analysis page uses (header, key numbers, figures, caveats, links) |
| `src/app/unrivaled-pay-role/page.tsx` | Analysis page: Unrivaled and the next WNBA contract |
| `src/app/unrivaled-3on3/page.tsx` | Analysis page: who thrives in 3-on-3 |
| `src/app/players/page.tsx` | Player lookup: search box and season filter |
| `src/components/PlayerSearch.tsx` | The search itself (a Client Component, because it reacts to typing) |
| `src/app/players/[slug]/page.tsx` | One page per player, built ahead of time from the JSON |
| `src/components/BeforeAfterBars.tsx` | The before/after bar chart, one per stat |
| `public/figures/` | Charts saved by the analysis notebooks |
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

Live at **https://wnba-offseason.vercel.app** (Vercel project `wnba-offseason`, Hobby plan).

How it was set up: in Vercel: **Add New → Project**, import `wbbanalysis-chloe/wnba-offseason`, and set **Root Directory** to `web`. The defaults (framework Next.js, `npm run build`) are right. After that, every merge to `main` redeploys.

## Adding an analysis page

1. Copy the chart PNGs from the analysis folder's `figures/` into `public/figures/`.
2. Make `src/app/<page-name>/page.tsx` from one of the existing analysis pages, using the pieces in `src/components/Article.tsx`.
3. Add a card for it in `src/lib/projects.ts`.

Headline numbers on the pages are typed in from each analysis README, so update them by hand if an analysis changes.
