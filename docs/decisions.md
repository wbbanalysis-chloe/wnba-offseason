# Decisions

Assumptions and method choices that shape the findings, logged as they're made. Each entry: the decision, why, and the alternative considered. See `docs/data-audit.md` for the data audit these first four came out of.

The first four entries below were approved by Chloe in PR #1 review (2026-10-01).

## 2026-10-01 — Derive 2022 season totals from `player_box`, don't wait on upstream

**Status:** Approved (Chloe, PR #1 review, 2026-10-01).

`sportsdataverse/wehoop-wnba-data`'s `player_season_stats` dataset is missing the 2022 season entirely (every other season from 2002–2026 is present). Rather than blocking on an upstream backfill, the pipeline will derive 2022 player-season totals by aggregating `player_box` game logs for that year, which **is** complete.

**Alternative considered:** wait for/file an issue against upstream and hold off on 2022 until it's backfilled. Rejected because it blocks the pipeline on someone else's timeline for a gap we can fill ourselves from data we already have.

## 2026-10-01 — Build per-game and per-40 stats from `player_box`, not by pivoting `player_season_stats`

**Status:** Approved (Chloe, PR #1 review, 2026-10-01).

Per-40, not per-36 — a WNBA game is 40 minutes (4×10), not the NBA's 48; per-36 was a leftover and has been corrected throughout (CLAUDE.md included).

`player_season_stats` is long-format (one row per stat) and only exposes ESPN's pre-rounded `avgMinutes`/per-game averages, not raw total minutes. Multiplying `avgMinutes × gamesPlayed` would compound that rounding. The pipeline will instead sum `minutes`, `points`, etc. directly from `player_box` game logs per player-season, which is exact and uses the same source table end to end.

**Alternative considered:** pivot `player_season_stats`'s long format into per-player-season rows and use ESPN's own averages/totals directly. Rejected for precision (rounding compounds) and because it doesn't cover 2022 (see above) — `player_season_stats` will still be used as a cross-check against our own rollups, not as the primary source.

## 2026-10-01 — Read `.parquet`, not `.csv`, from wehoop-wnba-data releases

**Status:** Approved (Chloe, PR #1 review, 2026-10-01).

Boolean columns (`did_not_play`, `starter`, `ejected`, `active`) are serialized inconsistently across season CSVs — `TRUE`/`FALSE` (uppercase) in the 2025 file, `true`/`false` (lowercase) in the 2026 file. A naive string comparison reading CSVs will silently miss rows (this bit the audit script itself). Parquet stores these as typed booleans and avoids the casing trap.

**Alternative considered:** read CSV for simplicity (no parquet library dependency) and normalize boolean strings ourselves. Rejected — reading parquet removes the failure mode entirely instead of patching around it, and pandas reads parquet natively.

_Follow-up (2026-10-01, PR #1 review): spot-checked 2023 and 2024 too — both use uppercase `TRUE`/`FALSE` like 2025, so the lowercase `true`/`false` form is a 2026-only change. Doesn't change the decision; parquet sidesteps it regardless of which years it affects._

## 2026-10-01 — Match offseason assignments to WNBA players by name, with a logged confidence/method, not by ID

**Status:** Approved (Chloe, PR #1 review, 2026-10-01).

`data/raw/offseason_assignments.csv` doesn't exist yet, and when it's built (likely from a source like the WNBA Offseason Player Tracker blog post) it almost certainly won't carry ESPN `athlete_id`s. The only existing cross-source ID crosswalk in wehoop-wnba-data (`player_crosswalk`) covers 2026 only and doesn't know about Unrivaled, Athletes Unlimited, or overseas leagues at all. The join will be primarily name-based, using `player_core` (date of birth, college) to disambiguate players who share a name, and will carry its own `match_method`/`match_confidence` columns (mirroring `player_crosswalk`'s pattern) so weak or ambiguous matches are visible and reviewable rather than silently wrong.

**Alternative considered:** wait for or build a dedicated ID crosswalk that spans offseason leagues before doing any matching. Rejected — no such crosswalk exists today and building one is its own project; logging match confidence lets us ship the name-based join now while keeping bad matches auditable.

## 2026-10-01 — Exclude the WNBA All-Star Game from all analysis

**Status:** Approved (Chloe, PR #1 review round 2, 2026-10-01).

`player_box`/`team_box` tag the All-Star Game with `season_type == 2`, the same as real regular-season games, but under fictitious team rosters that aren't on any real team's schedule (`TEAM CLARK`/`TEAM COLLIER` in 2025, `TEAM SPOON`/`TEAM COOP` in 2026 — the exact names and `team_id`s change every year). Left in, it makes every All-Star look like they were traded to a team that doesn't exist, and inflates games-played/team-minutes denominators.

**How:** before computing any measure that groups by player + team (games-played share, team-minutes share, usage%'s team denominator, team-change detection), drop rows where `team_display_name` matches `^TEAM ` (case-insensitive). Don't hardcode specific `team_id`s — they're reassigned each season, so the name pattern is the stable signal, not the id.

**Alternative considered:** filter by `season_type` alone. Rejected — the All-Star Game carries `season_type == 2`, identical to real regular-season games, so `season_type` can't distinguish it; the team-name pattern is required.

## 2026-10-01 — Usage% denominator uses `team_box.total_turnovers`

**Status:** Approved (Chloe, PR #1 review round 2, 2026-10-01).

`team_box` has three turnover-shaped columns: `turnovers`, `team_turnovers`, and `total_turnovers`. Verified empirically against every 2025 team-game row (624 team-game rows, both season types):
- `team_box.turnovers` equals the sum of `player_box.turnovers` for that `(game_id, team_id)` in every single row (0 mismatches) — i.e. `turnovers` is individual-only.
- `team_box.total_turnovers` equals `team_box.turnovers + team_box.team_turnovers` in every single row (0 mismatches) — i.e. `total_turnovers` is individual + team-charged combined. `team_turnovers` (shot-clock violations, 8-second backcourt, etc., not credited to a player) is nonzero in 403 of the 624 rows checked, so the distinction is real, not a column that's always zero.

Usage% will use `team_box.total_turnovers` as the "team TOV" input, matching the Basketball-Reference usage-rate convention (team turnovers including team-charged turnovers).

**Alternative considered:** `team_box.turnovers` (individual-only). Rejected — it would understate the true team turnover denominator by excluding team-charged turnovers, which are real possessions lost.

## 2026-10-01 — Exclude the Commissioner's Cup Championship Game from all analysis

**Status:** Approved (Chloe, PR #1 review round 3, 2026-10-01).

Per the data audit (§7): the Championship Game is tagged `season_type == 2` like a real regular-season game, uses real teams/rosters (not a fake roster like the All-Star Game), and is a genuine extra 45th game for the season's two Commissioner's Cup finalists. Confirmed for both 2025 (Lynx/Fever) and 2026 (Liberty/Aces).

**Verified directly against official stats, per the review request**, using Napheesa Collier (2025 Lynx, a finalist) as the test case: her `player_box` game log has 35 `season_type == 2` rows marked as played — 33 real Lynx games, plus the Commissioner's Cup Championship (`game_id 401736430`, 12 points) and her 2025 All-Star Game appearance (`game_id 401781604`, under the fictitious `TEAM CLARK` roster, 36 points). Removing *both* of those two rows and summing the remaining 33 games gives an **exact** match to her official 2025 season line on both Basketball-Reference and ESPN's stats page: 33 games, 755 total points (22.9 ppg), 7.3 rpg, 3.2 apg, 32.3 mpg, 1.6 spg, 1.5 bpg — every single stat checked matched exactly. This confirms the Commissioner's Cup Championship Game's stats (like the All-Star Game's) **do not** count toward official WNBA regular-season totals, and independently reconfirms the All-Star exclusion decision above via a different method (direct comparison to an external source rather than internal game-count arithmetic).

**How:** identify the Championship Game by `game_id`, joined from the `schedules` dataset's `notes_headline == "WNBA Commissioner's Cup Championship"` field (there's no team-name pattern to filter on, unlike All-Star, since it uses real team rosters) — `game_id 401736430` for 2025, `401857321` for 2026, re-looked-up each new season. Exclude it before computing any per-game/per-40/games-played/team-minutes measure.

**Alternative considered:** include it, on the grounds that it's real production from a real competitive game. Rejected — the exact match to official totals when excluding it (and the mismatch when including it) settles that the official record treats it as non-regular-season, so including it would make our numbers diverge from the standard everyone else is using.

## 2026-10-01 — Reversal: drop `player_season_stats` as a cross-check

**Status:** Approved (Chloe, PR #1 review round 3, 2026-10-01). **Supersedes part of** the "Build per-game and per-40 stats from `player_box`" decision above, which had proposed keeping `player_season_stats` as a cross-check against our own rollups.

**Upstream issue:** reported as [sportsdataverse/wehoop-wnba-data#29](https://github.com/sportsdataverse/wehoop-wnba-data/issues/29) (open as of 2026-10-06).

**Reason for the reversal:** the round-2 finding that `player_season_stats` holds career totals, not season totals, for most veteran players (62% of 2025's 170 players show a physically-impossible single-season `gamesPlayed`) means it can't serve as a reliable cross-check — for most players, "cross-checking" against it would mean comparing our correct single-season numbers against its career numbers, which would look like our pipeline is wrong when it isn't.

**Replacement:** once the pipeline exists, spot-check its output against official season totals (WNBA.com or Basketball-Reference) for 5–10 players, covering a mix of roles/teams/minutes levels, as a pipeline acceptance step before trusting the output — the same method just used to verify the Commissioner's Cup exclusion above (Napheesa Collier's 2025 line matched exactly once the Championship and All-Star games were excluded). This becomes a required acceptance check for the pipeline build milestone, not an optional nicety.

**Alternative considered:** keep using `player_season_stats` as a cross-check but only for players/seasons where its `gamesPlayed` looks plausible for a single season. Rejected — a "plausible-looking" career total (e.g. a rookie or a player returning from injury, where a low career game count coincidentally looks like a season total) is indistinguishable from a real season total without already knowing the answer, so this wouldn't actually be a reliable filter.

The entries below were approved by Chloe on 2026-10-06, before the Milestone 1 pipeline build (`feat/pipeline-player-seasons`). They came out of checking the 2015–2026 `player_box`, `schedules`, and `player_core` parquet files against the filters approved above.

## 2026-10-06 — All-Star exclusion widened: name pattern OR `EAST`/`WEST` OR schedule note

**Status:** Approved (Chloe, 2026-10-06). **Extends** the 2026-10-01 All-Star decision above, which was only checked against 2025–2026.

The `^TEAM ` pattern misses two All-Star Games in the 2015–2026 range: in 2015 (`game_id 400765572`) and 2017 (`400968106`) the rosters are named `EAST` and `WEST`. The schedule's All-Star note can't replace the name pattern either — it is missing for the 2023 game (`401558893`, `Team Stewart`/`Team Wilson`). No single signal covers all ten All-Star Games (there was none in 2016 or 2020).

**How:** exclude a game if any of these is true: a team's `team_display_name` matches `^TEAM ` case-insensitively (2018–2024 use mixed case, e.g. `Team Delle Donne`); a team is named `EAST` or `WEST`; or `schedules.notes_headline` contains "All-Star" (case-insensitive). The exclusion is by `game_id`, so both rosters go together.

**Safety net:** the pipeline fails if, after filtering, any team has only one regular-season game in a season. That structural check on its own catches all ten All-Star Games, so a future naming change can't slip through silently.

**Alternative considered:** use the one-game-team rule as the filter itself. Rejected as the primary rule because it says nothing about *why* a game is excluded; kept as the check that the named rules worked.

## 2026-10-06 — 2021 Commissioner's Cup final excluded by explicit `game_id` override

**Status:** Approved (Chloe, 2026-10-06). **Extends** the 2026-10-01 Commissioner's Cup decision above.

The 2022–2026 finals carry `notes_headline == "WNBA Commissioner's Cup Championship"`. The inaugural 2021 final does not: `game_id 401353913` (Seattle Storm vs. Connecticut Sun, 2021-08-12, `neutral_site == True`) carries the plain group-play note `"WNBA Commissioner's Cup"`. Evidence that it is the extra game: Seattle and Connecticut each show 33 `season_type == 2` games in 2021 while the other ten teams show 32, the same finalists-plus-one pattern as later seasons, and the schedule lists 61 Cup-noted games (60 group games + this one).

**How:** headline match for the Championship, plus a hardcoded override for `401353913` with this entry as its justification.

**Alternative considered:** infer it from `neutral_site == True` plus the Cup note. Rejected — an inference from one example is no safer than naming the one game, and it is less obvious to a reader.

## 2026-10-06 — A game counts as played when `did_not_play` is false and `minutes` is not null

**Status:** Approved (Chloe, 2026-10-06).

Across 2015–2026 regular-season rows: 157 appearances have `minutes == 0` because ESPN rounds minutes to whole numbers, and some carry real stats (up to 2 points) — these count as games played, matching how official game counts treat a brief appearance. 85 rows are not marked `did_not_play` but have null `minutes`, `active == False`, and no nonzero stat — these are inactive-roster rows and do not count.

**Alternative considered:** require `minutes > 0`. Rejected — it would drop real appearances and undercount games against official totals.

## 2026-10-06 — Team shares for traded players use an on-roster window

**Status:** Approved (Chloe, 2026-10-06). Applies to both share of team minutes and share of games played.

- **One team all season:** denominator is that team's full regular season (all its games; team minutes = sum of all its players' minutes), as in the data audit.
- **More than one team (145 player-seasons, 10 with three or more):** the season is split into stints, a stint being a run of consecutive box-score rows with the same team in date order. Each stint's denominator covers only that team's games from her first to her last box row of the stint, did-not-play and inactive rows included, since they show she was on the roster. Stint denominators are summed.

Share of team minutes = player minutes ÷ team player-minutes in the window, so a player on the floor for every minute scores 0.2. The pipeline fails if any player-season exceeds 0.2 beyond a small rounding tolerance (minutes are whole numbers per game).

**Known limits:** a single-team player signed late or waived early is still measured against the full season; a traded player's window can't see games before her first box row with a new team.

**Alternative considered:** each team's full-season minutes for every player. Simpler, but it understates every traded player's share.

## 2026-10-06 — Age is decimal years on the season's first regular-season game date

**Status:** Approved (Chloe, 2026-10-06). Closes open item 9 in `docs/data-audit.md`.

Age = (date of the season's first regular-season game − `player_core.date_of_birth`) ÷ 365.25 days. `player_core.age` is not used (frozen at file build time).

**Conflicting birth dates** — three players have two different `date_of_birth` values across `player_core` season files. Each was verified on Basketball-Reference on 2026-10-06 and the verified value is recorded with its source in `pipeline/dob_overrides.csv`:

| Player (`athlete_id`) | `player_core` values | Verified | Source |
|---|---|---|---|
| Myisha Hines-Allen (3142055) | 1996-05-30 (2018–2025 files), 1995-05-30 (2026) | 1995-05-30 | https://www.basketball-reference.com/wnba/players/h/hinesmy01w.html |
| Maddy Westbeld (4433424) | 2002-10-15 (2025), 2002-02-10 (2026) | 2002-02-10 | https://www.basketball-reference.com/wnba/players/w/westbma01w.html |
| Aziaha James (4433807) | 2005-02-22 (2025), 2002-11-19 (2026) | 2002-11-19 | https://www.basketball-reference.com/wnba/players/j/jamesaz01w.html |

All three verified values happen to match the 2026 file, but the pipeline does not rely on "most recent file wins": a conflict with no override stops the build.

**Missing birth dates** — four player-seasons have no `date_of_birth` in any season's file. Per Chloe, look up only those at or above 200 minutes; all four are below it, so age stays null: Makayla Epps 2017 (64 min), Aleah Goodman 2021 (3), Raina Perez 2022 (2), Li Yueru 2022 (80). (Li Yueru 2022 has an age since the 2026-11-19 ID merge below, from her other ID's birth date.) The pipeline fails if a player-season with 200+ minutes ever has a null age.

**Alternative considered:** take the most recent `player_core` file's value for conflicts. Rejected by Chloe — verify against an outside source and record it.

## 2026-10-06 — Pipeline output is parquet; JSON for the web app is a later export step

**Status:** Approved (Chloe, 2026-10-06).

`pipeline/build.py` writes `data/clean/player_seasons.parquet` (typed columns, list-valued `teams`). A later step will export JSON for the Next.js app. CLAUDE.md updated to match.

**Alternative considered:** write JSON directly, as CLAUDE.md originally said. Rejected — parquet keeps types for analysis; the app's JSON shape should be decided when the app exists.

## 2026-10-06 — Known data gaps carried into the pipeline (no decision needed)

- **One 2016 game is missing from `player_box`:** Seattle Storm vs. Connecticut Sun, 2016-05-28 (`game_id 400864463`, `STATUS_FINAL` in the schedule). Players on those two rosters will be one game short of official 2016 totals. No fix without a second source.
- **Minutes are whole numbers per game.** Season minutes can differ from Basketball-Reference by a few minutes, so the acceptance spot-check allows a small tolerance on minutes and Game Score per 40; counting stats must match exactly.

## 2026-10-06 — Source of truth for acceptance is WNBA.com game logs; Basketball-Reference differences are informational

**Status:** Approved (Chloe, PR #3 review, 2026-10-06).

The spot-check ran nine player-seasons against Basketball-Reference season totals. Games and points matched for all nine, and every counting stat matched exactly for the five 2024–2026 lines (Collier 2025, Morrow 2026, Sykes 2025, Wilson 2024, Clark 2024). Four older or low-minutes lines differed:

| Player-season | Differences vs. Basketball-Reference (pipeline / B-R) |
|---|---|
| Maya Moore 2015 | AST 116/115, STL 54/56, TOV 77/79, DREB 159/160 |
| Arike Ogunbowale 2020 | FGA 420/419, AST 75/76, STL 34/35, TOV 45/47, PF 53/54 |
| Breanna Stewart 2021 | BLK 49/48, TOV 47/46, DREB 233/234 |
| Sydney Colson 2023 | MP 139/135 (all counting stats match) |

**Cause:** the two sources disagree, not the pipeline. For those same four lines the pipeline matches the league's own game logs (stats.wnba.com, via sportsdataverse `wnba_stats_player_game_logs`) exactly on every counting stat. Ogunbowale's 2020 differences trace to individual games (e.g. 2020-07-26: 2 assists in both ESPN and WNBA.com, 3 on Basketball-Reference). Colson's minutes gap is rounding: ESPN and WNBA.com store whole minutes per game, Basketball-Reference sums seconds, and across 28 appearances of under five minutes that adds up to 4.

**How:** `pipeline/spot_check_reference.csv` holds both sources' lines with URLs. `python -m pipeline.spot_check` fails only on a mismatch against WNBA.com; Basketball-Reference mismatches are printed every run as information. Minutes and Game Score per 40 are allowed 1% against either source; everything else must be exact. Morrow 2026 has a Basketball-Reference line only — the WNBA.com 2026 game log upstream stops for her at 2026-07-22 (18 of her 27 games), so it can't be used for her.

**Alternatives considered:** require Basketball-Reference to match too (would mean sourcing older seasons from somewhere other than ESPN box scores, to agree with a secondary source over the league's own numbers); or switch the pipeline's box-score source to WNBA.com game logs (they match ESPN almost everywhere, but the 2026 gap above is unexplained). Neither taken.

## 2026-10-06 — Minimum minutes: 200 in a season

**Status:** Approved (Chloe, PR #3 review, 2026-10-06). This is the "minimum minutes threshold to avoid tiny samples" that CLAUDE.md's Method (v1) section says to decide and document here.

A player-season needs at least 200 regular-season minutes (after the All-Star and Cup Championship exclusions) to count in the analysis. **Why 200:** it is roughly five full games of minutes, so a single game doesn't dominate a player's rate. 1,513 of the 1,987 player-seasons in 2015–2026 meet it — between 105 (2020, a 22-game season) and 166 (2026) per season.

**How:** `data/clean/player_seasons.parquet` keeps every player-season regardless of minutes; the threshold is applied by whatever reads it, so the cut is visible and can be revisited without rebuilding. The pipeline uses the same line in one place: a player-season at or above it must have an age (`AGE_REQUIRED_MINUTES` in `pipeline/build.py`).

**Alternatives considered:** 100 minutes (would keep 1,683 player-seasons) and 400 minutes (1,192). Neither is rejected outright: 200 is the primary threshold, and when the analysis is built the main results will be rerun at 100 and 400 as a sensitivity check.

**2020 caveat:** whether a 200-minute line suits the 22-game 2020 season as well as a 44-game one has not been looked at. 2020 was a 22-game bubble season with many opt-outs; the analysis stage will include a robustness check excluding 2020.

## 2026-10-06 — Known discrepancies (logged, not fixed)

- **Three one-game differences in games played vs. WNBA.com.** A wider comparison (not part of the committed spot-check) summed WNBA.com game logs for every player in 2015, 2020, 2021, 2023, and 2025 and matched them to the pipeline by name: 776 matched player-seasons, 767 exact on games and every counting stat, none more than one minute apart. Six of the nine that differ do so on one stat only (turnovers in four cases, steals in one, field-goal attempts in one). The other three differ by one game played — Kalana Greene 2015 (pipeline 12 / WNBA.com 13), Han Xu 2023 (9 / 8), Destanni Henderson 2023 (16 / 15) — with points equal in each case. Cause not established.
- **Frida Eldebrink's birth date is wrong upstream.** `player_core` gives her an age of 18.4 at the start of 2016; she played professionally in Europe well before then. Her 2016 season is 44 minutes, so the 200-minute minimum excludes it and the bad age never reaches the analysis. Not corrected.
- **One 2016 game is missing from `player_box`** and **minutes are whole numbers per game** — see "Known data gaps" above.

## 2026-10-06 — Open item: players split across more than one `athlete_id`

**Status:** Resolved 2026-11-19 on `fix/player-id-merges`; see the entry below.

Li Yueru appears under two ESPN `athlete_id`s: `4422426` for 2022 (80 minutes, no birth date) and `4336633` for 2024–2026. The pipeline keys on `athlete_id`, so she is two different players in the output, and any before/after comparison across the split would miss her. This is the only case noticed so far; how many others exist is unknown.

**Plan (Chloe, 2026-10-06):** find every player split across `athlete_id`s — same normalized name and birth date, or same name in non-overlapping seasons — build a documented merge map, and report the candidate list to Chloe before applying it.

## 2026-11-19 — Merge players split across two `athlete_id`s

**Decision (Chloe approved the candidate list, 2026-11-19):** merge Li Yueru's 2022 ID `4422426` into her current ID `4336633`. It is the only split found.

**How the candidates were found:** all 564 `athlete_id`s in the output were compared three ways: (1) the same name after removing accents, punctuation and suffixes; (2) similar names (fuzzy match above 0.8, or the same words in a different order) in seasons that don't overlap; (3) the same birth date. Only Li Yueru matched as one person. Name changes (e.g. Skylar Diggins-Smith, Nia Coffey/Brodie, Maria Vadeeva/Kliundikova) already share one ID. All 17 same-birth-date pairs are clearly different players (e.g. A'ja Wilson and Beatrice Mompremier).

**How:** `pipeline/id_merges.csv` lists `old_athlete_id → new_athlete_id` with the evidence and approval date. `build.apply_id_merges` rewrites `player_box` and `player_core` before anything is grouped by player, and refuses chained merges (A → B → C). Output still has 1,987 player-seasons; the only change is Li Yueru 2022, which now carries ID `4336633` and an age (23.1). Spot check: 128/128 against WNBA.com.

**Alternative considered:** fix the ID only in downstream tables. Rejected: every later step would have to remember it, and age, stints and team shares are computed in the pipeline.

## 2026-12-02 — WNBA Game Score (secondary metric, built after seeing results)

**Status:** Approved (Chloe, 2026-12-02). **Built after the main Study 1 result was known**, so it is a secondary/robustness outcome. Hollinger's Game Score per 40 stays the pre-planned main outcome.

**Why:** Hollinger set Game Score's weights by judgment for the NBA, and no one has retuned them for the WNBA. A made 2 nets +1.7 and a miss −0.7, so a player comes out ahead shooting 29% on 2s. No public source has derived and tested Game Score weights on WNBA data. Research notes: https://claude.ai/artifact/GrBB4BqDSbyjMJ4sDRVSgv

**The recipe (fixed for every season, past and future):**
- **Shot values come from possession math with that season's league averages**, the same idea as PER's yearly constants:
  - made 2 = 2 − ppp, made 3 = 3 − ppp, made FT = 1 − 0.44·ppp
  - missed FG = −ppp·(1 − orb), missed FT = −0.44·ppp
  - ppp is league points per possession and orb is the league offensive rebound rate. ppp rose from 0.97 (2015) to 1.06 (2026).
- **The other seven weights are fixed numbers** in `pipeline/wnba_game_score_weights.csv` (version 1): OREB 0.20, DREB 0.67, AST 1.03, STL 1.05, BLK 0.41, TOV −1.03, PF −0.15.
  - They come from a regression of each player's game plus/minus on her box-score counts and minutes, over 51,404 regular-season player-games from 2015 to 2026.
  - The regression uses team-season fixed effects, so each player is compared only to her teammates, and standard errors are clustered by game. R² is 0.148.
  - A refit is a new version on a stated schedule (suggested: every five seasons), never automatic.

**Validation:** first fit on 2015–2022, then tested on 2023–2026, which the fit never saw.

| Test | Hollinger | WNBA Game Score |
|---|---|---|
| Player-game plus/minus explained (R²) | 0.117 | 0.146 |
| Correlation with team point margin | 0.835 | 0.885 |
| Correlation with the same player's next season | 0.753 | 0.745 |

- A leave-one-season-out check found no systematic over-rating of high-assist or high-usage players (p = 0.48 and 0.89).
- Turnover-heavy players do slightly worse on the court than their score says (p = 0.02, clear in only 1 of 12 seasons). This is logged for a future check.
- The assist weight has drifted down about 0.02 a year, which is why the weights are versioned rather than frozen forever.

**Study 1 rerun** (notebook section 6): same null result. In model 2, Unrivaled vs rest is +0.08 (95% CI −0.72 to +0.88).

**Alternatives considered:**
- Pure regression weights for shots. Rejected: a made 2 came out at only 0.76, which under-rated efficient scorers (Kelsey Mitchell 2026: 55% on 2s, 45% on 3s).
- Hollinger's shot weights. Rejected: they reward volume shooting.
- Rebounds by possession math (OREB 0.75 / DREB 0.25) and assists at Hollinger's 0.7. Both did worse on held-out seasons.
- Adjusting the formula to move individual players (e.g. Caitlin Clark). Rejected: that is tuning to opinion, and her gap between box score and on-court results flips sign from year to year.

**Known limits:** box scores barely see defense. The 2026 champion Valkyries outscored opponents by 7.1 a game, but their box scores predict +2.2 (the largest miss of 2026). Blending in adjusted plus/minus, as Box Plus/Minus does, is future work.

## 2026-12-02 — Robustness: offseason leagues compared with each other (added after seeing results)

**Status:** Requested by Chloe, 2026-12-02. **Added after the main Study 1 result was known**, so it is a robustness check, not a planned test.

**Why:** Rest is the weakest comparison group (31 player-offseasons, mixes rest with injury recovery, unusually bad 2023→2024), and if better players are the ones who play in an offseason league it is also the least similar group. Comparing the leagues with each other removes rest from the question.

**How (notebook section 7):** For each pair (Unrivaled vs overseas, Unrivaled vs AU, AU vs overseas), keep only those two groups in the 200-minute main sample and run the model 2 and model 3 regressions, clustered by player, for Hollinger Game Score per 40 and the WNBA Game Score per 40. Holm-adjusted p-values across the three pairs within each model and metric.

**Result:** no pair differs (smallest raw p = 0.24; all Holm-adjusted p ≥ 0.73). Unrivaled vs overseas could detect a gap of about 1.2 Hollinger Game Score per 40 points.

**Alternative considered:** keep all four groups in one regression and just switch the reference category. That lets rest still shape the year effects and control coefficients, which is what this check is meant to avoid. The estimates are similar either way (e.g. Unrivaled vs overseas, model 2: +0.12 two-group vs +0.21 all-group).

## 2026-12-02 — Robustness: injured players vs. true rest (added after seeing results)

**Status:** Approved by Chloe, 2026-12-02. **Added after the main Study 1 result was known**, so it is a robustness check, not a planned test.

**Why:** the rest group means "not found in a collected offseason league", which mixes players who chose to rest with players recovering from injury or surgery. Injured players could make rest a misleading comparison group.

**Labels (`data/study1/rest_injury_labels.csv`):** each of the 31 rest player-offseasons in the main sample, hand-labeled from news and team reports.
- `injury_rehab` (11): a report of an injury, surgery or illness that kept her out of winter play or that she was recovering from in the offseason. Every row has a `source_url`.
- `true_rest` (19): no such report found. This is absence of evidence, so a few could be unreported injuries.
- `unclear` (1): Nyara Sabally 2025-26, knee problems during 2025 but no report of offseason rehab.
- `confidence` = medium for two injury labels on weaker sources: Tiffany Mitchell 2024-25 (sepsis; timing within the offseason not confirmed) and Hailey Van Lith 2025-26 (ankle; one fan-site source).

**How (notebook section 8):** rerun models 2 and 3, both Game Scores, dropping `injury_rehab` rest players (main version keeps `unclear` as true rest; strict version drops her too).

**Result:** same null. Injured rest players changed by −0.46 on average vs +0.16 for true rest, so they were pulling rest down; without them every gap shrinks toward zero (Unrivaled model 2: +0.44 → −0.06, p ≈ 0.9).

**Alternatives considered:** move injured players into a fourth "injured" group instead of dropping them (too small at 11 to estimate); label injuries from a structured injury database (none public and free for the WNBA covering these offseasons).

## 2026-12-03 — Exploratory: first 10 games of the next season (added after seeing results)

**Status:** Requested by Chloe, 2026-12-03. **Added after the main Study 1 result was known**, so it is exploratory, not a planned test.

**Why:** an offseason effect (sharpness coming out of Unrivaled in March, or fatigue from a long overseas season) would most likely show early in the WNBA season and could fade by the end of it. A full-season average would hide that.

**How (notebook section 9):** `python -m pipeline.first_ten_games` sums each player's first 10 regular-season games played (same filters, ID merges and Game Score formula as `build.py`; DNPs don't count) into `data/study1/first10_game_score.csv`. Two versions, models 1–3, clustered by player:
- A. full season before (200+ min) → first 10 games after.
- B. first 10 games before → first 10 games after.
On each first-10 side the player needs 10 games played and **100+ minutes** across them. 200 minutes in 10 games would keep almost only starters.

**Result:** null for every group in both versions (all p ≥ 0.25). A: Unrivaled +0.4 to +0.9 vs rest, close to the full-season estimates. B: Unrivaled −0.5 to +0.5. The change is noisier over 10 games (SD 4.0 in A, 4.5 in B, vs 3.1), so the detectable gap for Unrivaled is about 2.3 (A) to 2.9 (B), vs 1.7 for full seasons.

**Alternatives considered:** first N games by calendar date (e.g. through June 15) instead of a fixed game count. Teams play different numbers of games by a given date, so a fixed count compares like with like. First 5 or 15 games: 5 is too noisy, and 15 is already a third of a 44-game season.

## 2026-12-07 — Breakout prediction for 2027 (separate from Study 1)

**Status:** Choices made by Chloe, 2026-12-07. New question, not part of Study 1: using WNBA data alone, who is likely to break out in 2027? Code: `analysis/breakout.py`; outputs in `data/breakout/`.

**Definition of a breakout (Chloe chose option 1 of 3):** season s+1 is a breakout if all of these hold:
- her **Game Score per team game** (season Game Score ÷ her team's games) rises by at least the 95th percentile of all year-over-year changes, 2015–2026 (5.25 for Hollinger Game Score);
- she finishes season s+1 in the league's **top 40** by Game Score per team game;
- she was **never top 20** before. This rules out stars returning from injury (Caitlin Clark 2026, Breanna Stewart 2026).
This gives 39 breakouts from 2016 to 2026. It includes Veronica Burton 2025, Gabby Williams 2025 and Jessica Shepard 2026. Williams's 2026 does not count, because her Game Score per team game fell (rank 21 → 41). Rookies like Olivia Miles 2026 can't be predicted, because they have no earlier WNBA season.
- *Alternatives considered:* (2) going from outside the top 60 into the top 30, which misses Shepard 2026; (3) team minutes share up 5+ points and Game Score per 40 up 3+, which catches only Burton.

**Candidates:** 200+ minutes in the season before, and never top 20. Chloe asked for a sensitivity check at 100/200/300/400 minutes (`minutes_sensitivity.csv`). 200 did best in the backtest (model 10 of 80 picks; 6, 5 and 3 at the other floors), but the differences are only a few picks. A floor of 300 or more drops many future breakouts, because they came from small roles (Burton had 396 minutes in 2024).

**Ranking (Chloe chose "both side by side"):**
- **Model:** logistic regression on Game Score per 40, team minutes share, age, TS%, games share, seasons in the data, and minutes, all from the season before. Each feature is standardized.
- **Checklist:** under 12% of team minutes, age 29 or younger, ranked by Game Score per 40. **Its cutoffs were chosen after looking at every season**, so its backtest is flattering.

**Honest accuracy (rolling backtest):** for each season from 2018 to 2025, the model is fit only on earlier seasons and names a top 10 for the next season. Model: 10 hits in 80 picks. Checklist: 8. Random picks: about 2.7. That is about 3 to 4 times chance, but roughly 1 in 8 named players breaks out. The probabilities run high: across the backtest the model expected 30 breakouts and 23 happened. Read the ranking, not the percentages.

**Left out on purpose:** a teammate leaving or getting hurt. It clearly matters (Olivia Miles got a bigger role while Napheesa Collier played 16 games in 2026), but 2027 rosters aren't known until free agency. It can be added as a separate check later. A rising trend the season before did not predict a breakout.

**Check:** `--metric wnba` reruns everything with the WNBA Game Score: 35 breakouts, model 6 of 80, checklist 5, random 2.2.

## 2026-12-07 — Breakout prediction: hand exclusion from the 2027 list

**Status:** Chloe, 2026-12-07.

Chennedy Carter is removed from the 2027 candidate list. **Excluded by analyst judgment: uncertain 2027 roster status.** The model and checklist both ranked her #1, on 219 minutes in 2026.

- Exclusions live in `analysis/breakout_exclusions.csv`, with the season they apply to and a reason. They affect only the forward-looking list.
- The model fit, the backtest and the past-breakout labels are unchanged. This is a judgment about whether a player will be on a 2027 roster, not about the method.
- *Alternative considered:* keep her on the list with a note. Rejected because the list is meant to name players likely to play in 2027.

## 2026-12-07 — Breakout prediction: WNBA Game Score becomes the main measure

**Status:** Chloe, 2026-12-07. This replaces the "main metric" part of the first breakout entry above. Hollinger's Game Score is now the check (`--metric hollinger`; files with the `_hollinger` suffix).

**Why:** the WNBA Game Score fits the women's game better (see the 2026-12-02 entry). Study 1 is unchanged; this applies only to the breakout analysis.

**What changed (200-minute floor):**
- **Breakouts:** the jump threshold is 3.96 WNBA Game Score per team game, which gives 35 breakouts from 2016 to 2026 (Hollinger: 39). Burton 2025 and Gabby Williams 2025 are still breakouts. **Jessica Shepard 2026 no longer counts:** she ranked 18th in 2023 on the WNBA Game Score, so she is treated as a former top-20 player coming back.
- **Backtest:** the model gets 6 of 80 picks, the checklist 5 and random picks 2.2 (Hollinger: 10, 8 and 2.7). There are fewer breakouts to find (18 in the backtest pool, versus 23).
- **Minutes limits** (model hits of 80): 100 → 5, 200 → 6, 300 → 4, 400 → 2. 200 is still best.
- **The 2027 list changed a lot.** The model now leans mostly on "small role", and its top 10 is mostly players with 200–350 minutes. The checklist list (Leite, Mack, J. Harrison, Holmes, Nelson-Ododa, Malonga, Sabally …) changed less.

**Alternative considered:** keep Hollinger as the main measure because its backtest is stronger. Not chosen. A better backtest can come from rewarding the scoring volume that coaches also reward with minutes, so it doesn't by itself make Hollinger the better measure of a player's value.

## 2026-12-07 — Breakout prediction: who counts as a "former star"

**Status:** Chloe, 2026-12-07 (option 1 of 3).

**Problem:** the first rule treated anyone ever ranked top 20 as a former star, so her jump didn't count. On the WNBA Game Score that excluded Jessica Shepard 2026, who won Most Improved Player. She had ranked 18th in 2023, but in 2025 she played 40 of 44 games in a small role.

**New rule** (`former_star()` in `analysis/breakout.py`): a player is a former star, and her jump is a comeback, if she was **ever top 10**, or she was **top 20 and played under 60% of her team's games** in the season before.

**What changed (WNBA Game Score):**
- Breakouts go from 35 to 39. Added: Shepard 2026, Jordin Canada 2026, Nneka Ogwumike 2016, Diana Taurasi 2018.
- Taurasi 2018 is a known false positive. She was a star before 2015, when our data starts.
- Clark 2026 and Stewart 2026 stay out.
- Backtest: the model gets 7 of 80 picks, the checklist 6 and random picks 2.0.

**Alternatives considered:**
- Exclude only top-20 players who missed games. That would let healthy MVP-level seasons count as breakouts: Parker 2020, Wilson 2020, and Stewart 2026 on Hollinger.
- Keep the old rule.

## 2026-12-07 — Breakout prediction: checks against MIP voting and team context (exploratory)

**Requested by Chloe, 2026-12-07.**

**MIP check** (`analysis/breakout_validation.py`, `data/breakout/mip_check.csv`; sources in `mip_voting_2016-2026.csv`, from Basketball-Reference voting pages):
- The rule calls 8 of 11 MIP winners (2016–2026) breakouts, and 15 of 38 top-3 vote-getters.
- The winners it misses improved mostly in efficiency from an already decent rank (Jackie Young 2022, Brionna Jones 2021), or mostly on defense (DiJonai Carrington 2024, who also finished 44th).
- Lowering the jump bar to the 90th or 85th percentile catches no more winners and labels far more breakouts, so the 95th-percentile bar stays.

**Team context** (`analysis/breakout_context.py`; head coaches in `head_coaches.csv` from Basketball-Reference team pages, one source per row). All of these describe the season being predicted:
- **Coaching change:** start-of-season coach versus the previous season's final coach; expansion teams count as a change.
- **Expansion team.**
- **Moved teams:** relocations are not moves.
- **Returning competition:** her new teammates' minutes share from last season.
- **In-season absence (hindsight only):** the share of those minutes lost to games missed.

**Results:**
- Expansion: 14% of candidates broke out, against 3% (3 of 21; only two expansion years).
- Coaching change and moving teams: no difference.
- Low returning competition: a small effect.
- In-season absence: about 5% against 2–3%, but it is only known in hindsight.
- In the backtest, limited to players who made a roster the next season, the box-score model gets 9 of 80. Adding team context gives 8, and adding in-season absence too gives 10. None of these features changes the model; they are kept as analysis.

## 2026-12-07 — Single-file notebook version of the breakout prediction (`bsan6030_breakout/`)

This version reads one raw CSV and does all cleaning in the notebook, so the notebook rebuilds everything from the stacked raw box scores instead of reading the pipeline's parquet.

- **Same definitions** as `analysis/breakout.py`: WNBA Game Score, top-5% jump, top 40, former-star rule, 200-minute floor, Carter exclusion (same neutral wording). The notebook reproduces the 1,987 player-seasons, 39 breakouts and the model backtest (7 of 80 against 2.0 random).
- **No age.** Birth dates are in a different file (`player_core`), so age is left out. *Alternative considered:* a second input file, left out to keep the notebook to one input. The model without age gives the same 2027 top 10 in the same order, and the same backtest.
- **One ranking, not two.** The checklist used age (29 or under); without it, its top 10 fills up with veterans. This version shows only the model, plus a pivot table of breakout rates by role and Game Score per 40.
- **League points per possession and offensive rebound rates** are typed into the notebook (from team box scores, another file), rounded to 4 decimals. Game Scores differ from the pipeline's by under 0.05.

## 2026-12-07 — BSAN 6030 final project: who thrives in Unrivaled's 3-on-3 format

**Status:** Topic and position grouping chosen by Chloe, 2026-12-07. Metric, minutes floors and season pairing proposed by Claude, awaiting her review in the PR. Replaces the FIBA World Cup topic for the course (that draft stays on its own branch).

**Question:** do guards and forwards/centers differ in how much they rise or fall in Unrivaled compared with the WNBA season just before? User: Unrivaled's player selection staff.

**Input file:** `unrivaled_3on3/unrivaled_wnba_stats_2024-2026.csv`, built by `unrivaled_3on3/build_input_csv.py`. It stacks the Unrivaled stats (per game, as scraped) and WNBA 2024 and 2025 season totals summed with `pipeline/build.py`'s own filters. No cleaning happens in the build, because the course grades the cleaning in the notebook. The WNBA rows match `player_seasons_2015-2026.csv` exactly on games, minutes and points (339 of 339).

**Choices:**
- **Pairing:** Unrivaled season S with WNBA season S−1 (the season that just ended). Matching on names with accents removed (Azurá Stevens, Temi Fágbénlé). Kiki Jefferson drops (no WNBA 2024 season).
- **Minutes floors:** 100+ Unrivaled minutes (about five full games) and 200+ WNBA minutes. 74 of 92 paired player-seasons (52 players) remain.
- **Position groups:** ESPN's G vs F and C together. Only 9 center seasons.
- **Measure:** percentile rank on Game Score per 40 within each Unrivaled season's group, in each league. Rank change = Unrivaled minus WNBA. Ranks, because Unrivaled Game Score per 40 is about double the WNBA's, so raw values can't be compared directly. eFG% change is a secondary measure that compares directly.

**Result:** no position difference (guards +0.2, forwards/centers −0.3 average rank change). WNBA and Unrivaled Game Score per 40 correlate at 0.57. Rank change doesn't repeat for the 22 players with two seasons (r = 0.01).

**Alternatives considered:** group by WNBA role tier (rejected: built from the WNBA numbers being compared, so regression to the mean drives it; top third falls −16, bottom third rises +19), or by 3-point rate. Raw Game Score per 40 ratio instead of ranks (a ratio rewards low WNBA baselines the same way).

## 2026-12-16 — Unrivaled 3-on-3 analysis becomes a portfolio piece

**Status:** Chloe chose to finish this as a public portfolio piece, 2026-12-16. The analysis and every number in it are unchanged from the 2026-12-07 entry above.

- Folder renamed `bsan6030_unrivaled/` → `unrivaled_3on3/`, notebook `FinalProject_Barroukh.ipynb` → `unrivaled_3on3_analysis.ipynb`, so the names say what the work is rather than which course it came from. The notebook's Colab fallback URL points at the new path.
- The notebook now also saves its three charts to `unrivaled_3on3/figures/` so the README can show them.
- README rewritten for a reader outside the course: findings first, then method, limitations, how to run.
- *Alternative considered:* keep the course folder name for traceability. Not chosen; the README's last section says where the work started.

## 2026-12-16 — Follow-up: does an Unrivaled spot lead to a bigger WNBA role or salary? (`unrivaled_role/`)

**Status:** Design chosen by Chloe, 2026-12-16: compare Unrivaled players with similar non-Unrivaled players on minutes share and games-started share, plus next-season salary. Sample rules and model details below were proposed by Claude and are open for her review in the PR.

**Salary data:** Her Hoop Stats WNBA Salary Cap Database, 40 team cap sheets (2024: 12 teams, 2025: 13, 2026: 15), saved 2026-12-16 to `data/raw/herhoopstats_salary/` (git-ignored) and parsed by `unrivaled_role/build_salaries.py` into `wnba_salaries_2024-2026.csv` (566 player-seasons; source URL on every row).
- Values are **cap hits**, not base salary: prorated for mid-season signings, and a waived player's hit stays with her old team. A player on two teams in a season gets the sum.
- Only each page's own season is kept; later years on a page are future contract years.
- Spot checks: Caitlin Clark 2024 $76,535 (her rookie-scale salary), A'ja Wilson 2025 $200,000, Napheesa Collier and A'ja Wilson 2026 $1,400,000 (supermax). Cap per season read from the same pages: $1,463,200 / $1,507,100 / $7,000,000.
- **Salary measure = cap hit ÷ that season's cap**, because the 2026 CBA raised the cap ~4.6×. *Alternative considered:* dollars, or log dollars with a year effect. Dollars would mostly measure the new CBA; a cap share also keeps the supermax and the minimum at similar shares across years (supermax 16.5% → 20%, minimum 4.4% → 3.9%).
- Name matching to the Study 1 table (accents and punctuation removed): every player with a WNBA season before matched. Five players who played the season after (all under 100 minutes, e.g. Bree Hall, Madison Scott) have no cap hit on any page, likely short contracts that were waived.

**Games started:** from the same sportsdataverse box scores and filters as `pipeline/build.py` (`starter` column), with the Li Yueru ID merge applied. Share of team games started = starts ÷ (games played ÷ share of team games), so it uses the same team-games window as the Study 1 table. Every player-season's games matched the pipeline's count.

**Sample:** Study 1 table rows (played in the WNBA the season before), who also played the season after and had 200+ WNBA minutes the season before. 239 of 339 rows; 89 Unrivaled. *Alternatives:* no minutes floor (run as a sensitivity check, same conclusions); counting a player who didn't play the season after as zero role (not done: Study 1 already covered availability, and zero would mix injuries into "role").

**Unrivaled flag:** `in_unrivaled` (on an Unrivaled roster that winter), not Study 1's `offseason_group`, which assigns multi-league players to the league where they played more minutes. The question is about getting the spot.

**Model:** OLS of each change on the Unrivaled flag + starting level of the same outcome + Game Score per 40 before + age + offseason, SEs clustered by player. *Alternative considered:* nearest-neighbor matching. The regression uses every player and is what Study 1 used; with 150 comparison rows, matching would throw away data.

**Selection check:** players who joined Unrivaled for the first time in 2026, over 2024 → 2025 (before any of them played Unrivaled), vs other non-Unrivaled players that offseason. 72 players, 17 newcomers.

**Result:** pay share +1.6 points vs similar players (95% CI +0.8 to +2.5; +1.7 in each offseason alone; +1.8 with no floor). Minutes share +0.9 (CI −0.2 to +2.1), starts share +7.3 (CI −2.1 to +16.8). Selection check: newcomers' minutes share +3.4 and starts +28 the year before joining (both clear of zero), pay share +0.6 (CI −0.8 to +2.0). Reading: Unrivaled recruits players whose roles are already growing; the pay gain doesn't show the same head start.

## 2026-12-16 — Follow-up: free agents vs free agents (2026 salary check)

**Status:** Added after Chloe asked how the analysis accounts for 2026's large free-agent class under the new CBA. Check only; the main result and model are unchanged.

- **Data:** the "2026 Signing" column of Her Hoop Stats' all-players page (https://herhoopstats.com/salary-cap-sheet/wnba/players/, saved as `players_2026.md`), joined by Her Hoop Stats player URL into `wnba_salaries_2024-2026.csv` (`signing`) and `role_table.csv` (`signing_after`). Types: UFA, RFA, Reserved, Core, Rookie, Hardship, 7D, Dev, UP, "--". No equivalent exists on the 2024 or 2025 pages.
- **Check (2025-26 offseason, main sample, 129 rows):** control for signing type → +1.6 (p = 0.009). Only players who signed a new veteran deal (UFA, RFA, Reserved or Core; 90 rows, 34 Unrivaled) → +2.5 (95% CI +0.9 to +4.1). UFA only (61 rows) → +1.8 (CI −0.2 to +3.7). Share signing a new veteran deal: 67% of Unrivaled players, 72% of the others.
- **Reading:** free-agent status doesn't explain the 2026 pay gap. 2024-25 can't be checked this way.
- *Alternative considered:* inferring a new contract from a change in cap hit. Rejected because it uses the outcome to define the sample.

## 2026-12-16 — Web app v1: portfolio site with Unrivaled pages and player lookup (`web/`)

**Status:** Stack chosen by Chloe, 2026-12-16 (Next.js on Vercel, as planned in CLAUDE.md). Site layout chosen by Chloe the same day: a home page with one card per analysis and one page per analysis. This first version has the two Unrivaled analyses and the lookup; Study 1, WNBA Game Score and the breakout prediction get their pages in later PRs. Page contents proposed by Claude, for her review in the PR.

- **Lookup scope:** Unrivaled players only (65 players, 93 Unrivaled seasons), not every offseason group. *Alternative considered:* all 339 player-offseasons with a league filter. More to build and review for v1.
- **Data path:** `unrivaled_role/export_web_data.py` writes `web/src/data/unrivaled_players.json` from the two analysis tables. The app computes nothing, so every number on the site traces to a CSV in the repo. CLAUDE.md's plan was JSON exported from the pipeline's parquet; these tables are the analysis outputs built from that parquet.
- **What a player page shows:** her Unrivaled per-game line, then her WNBA season before vs after each Unrivaled winter as four small bar charts (minutes share, starts share, Game Score per 40, cap share), one chart per stat because the scales differ. No adjusted comparison per player: a regression effect is about groups, so per-player pages show only what happened, with a note that one player's change has many causes.
- **Headline numbers** on the analysis pages are typed in from the analysis READMEs, not recomputed. If the analysis changes, they need updating by hand.
- **Position:** her most recent WNBA position from ESPN (Unrivaled lists none). Kiki Jefferson has no WNBA rows, so no position or WNBA comparison.

## 2026-12-16 — Player profiles across leagues (v1: WNBA, Unrivaled, AU, overseas)

**Status:** Scope chosen by Chloe, 2026-12-16 (all leagues including college and FIBA, built in three PRs). The choices below are Claude's proposals for her review in this PR.

- **One row per player × league × season × team/competition**, all leagues in the same columns. *Alternative:* one wide row per player-year; rejected because a player can have several winter stints in one year (Fenerbahçe = EuroLeague + Turkish league).
- **Player ID = ESPN athlete ID** when she's played in the WNBA; otherwise a league-prefixed ID (`au:<name>`, `unr:<slug>`, `ovs:<name>`). Non-WNBA AU players are kept so every AU season has a profile.
- **Name matching is exact after removing accents and punctuation.** Nicknames go in `player_profiles/name_overrides.csv` and need an approval date. *Alternative:* fuzzy matching; rejected because close names are often different people (e.g. Danni McCray vs Danielle McCray).
- **Pending:** Kiki Harrigan (AU 2022) → Mikiah Herbert Harrigan (4065759). Not linked until Chloe approves.
- **Unknown stays empty, never zero** (overseas stints without games or minutes).
- **No TS% for Unrivaled** (free throws worth 1–3 points). *Alternative:* compute it anyway with a note; rejected as misleading.
- **Unrivaled totals = per game × games** (the site only publishes per-game numbers), labeled `per_game_x_games_approx`.

## 2026-12-16 — Player profiles: college seasons

**Status:** Proposed by Claude for Chloe's review (part 2 of 3).

- **Source:** sportsdataverse ESPN women's college basketball box scores, 2005-06 to 2025-26, summed to player × season × team. Includes conference and NCAA tournament games (how college totals are normally reported). *Alternative:* regular season only, to match the WNBA rows; rejected because the totals then wouldn't match any official college stat line.
- **Link by ESPN ID first.** ESPN uses one ID for college and pro for recent players. Old pro IDs under 100,000 were reused for unrelated college players (IDs 1048 and 1053), so an ID match with a different name on one of those is dropped.
- **Name fallback for older players** (who had a separate college ID): exact name after removing accents, career ending within 8 seasons before her first WNBA season, and only when exactly one college player fits. Ambiguous cases go to `college_review.csv` unlinked. *Alternative:* also match on school; not available in the WNBA data.
- **Partial seasons are flagged, not dropped:** before 2013-14, or under 25 team games in ESPN's data.

## 2026-12-16 — Player profiles: FIBA senior national-team events

**Status:** Source chosen by Chloe (read FIBA through the Firecrawl connector, 2026-12-16). Other choices proposed by Claude for her review (part 3 of 3).

- **Source:** each player's fiba.basketball page, "National Team: Senior" table (games, and points, rebounds, assists per game, per event). No minutes on that page, so totals are per game × games and per-40 is empty. *Alternative:* game box scores, which have minutes; rejected because FIBA loads them with JavaScript, and it would take thousands of pages.
- **Who was searched:** WNBA players with 500+ career minutes, plus everyone without US college history. *Alternative:* all 563; rejected to keep the page count near what Chloe approved.
- **Link check:** a FIBA page counts only if its name equals the WNBA name (accents removed) and its birth date equals ours. All 134 passed.
- **Youth events left out** (profiles start at college). **Year = FIBA's event year** (EuroBasket 2027 qualifiers played in Nov 2026 show as 2027).
- **The input file is committed** (`player_profiles/inputs/fiba_national_team.csv`), because re-collecting it costs paid page reads; `collect_fiba.py` shows how it was parsed.

## 2026-12-29 — LA launch plan, part 1: Sparks attendance and Unrivaled's published numbers

**Status:** Scope chosen by Chloe, 2026-12-29 (full market sizing in three parts: attendance, fan targeting, seats-and-revenue estimate). The choices below are Claude's proposals for her review in this PR.

- **Demand measure = announced WNBA attendance** from the sportsdataverse schedules. It counts tickets distributed (comps included), as reported by each team. *Alternative:* resale prices or sell-through rates; not public game by game for past seasons.
- **2020 and 2021 dropped** (bubble, then COVID capacity limits). Rows are counted before and after in the notebook.
- **Effects estimated on 2023–2026 only**, the current boom era with the current TV deals. *Alternative:* all of 2015–2026 with season baselines; rejected because the league changed too much (expansion, new TV partners, the 2024 surge) for one weekend or TV effect to describe both eras.
- **Weekend = Friday to Sunday, in the home team's local time.** ESPN stores tip-off in UTC, where a 7 p.m. Pacific game is already the next day.
- **Out-of-town neutral games dropped, in-town ones kept** (LA's 2026 game at USC's Galen Center stays; Atlanta's 2025 game in Vancouver goes).
- **Road draw = crowd ÷ the home team's average that season**, averaged over a visitor's road games across all arenas. *Alternative:* LA games only; rejected because LA sees each visitor only 2–3 times a year.
- **Star test:** each visiting player-season with at least 5 road games played and 3 missed, comparing crowds with and without her after removing home team × season, weekend and month. Reported with how many "significant" results chance alone would give (5% of tests). *Alternative:* a hand-picked star list only; rejected because it hides how noisy the test is.
- **Unrivaled's own numbers are hand-compiled** in `la_launch/unrivaled_public_numbers.csv`, one row per published figure with its source URL. Tour-stop revenue per fan is a reference point only: arena one-nighters aren't home-venue nights.
