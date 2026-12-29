# Player profiles: one career history per player, across every league

Each league keeps its own stats in its own format. This folder puts them on one
timeline per player: college, her WNBA summers, what she did each winter
(Unrivaled, Athletes Unlimited or an overseas club), and her senior national
team (FIBA). It's the data behind the
player pages on the portfolio site.

**Covers** WNBA 2015–2026, NCAA Division I 2005-06 to 2025-26, Unrivaled
2025–2026, Athletes Unlimited 2022–2026 and overseas club stints in 2024-25 and
2025-26, and FIBA senior national-team events (Olympics, World Cups,
continental championships and their qualifiers).

## Output (`output/`)

| File | One row is | Use it for |
|---|---|---|
| `player_league_seasons.csv` | one player × league × season × team/competition | analysis; every league in the same columns |
| `players.csv` | one player | the profile header: name, birth date, which leagues and years |
| `profiles.json` | one player, with her seasons nested inside | the website |
| `name_crosswalk.csv` | one league name → player link | auditing how every non-WNBA name was matched |
| `college_review.csv` | one college link that was dropped or is ambiguous | deciding the leftover college matches |
| `fiba_review.csv` | one FIBA player page not used (birth dates disagree) | checking the leftover FIBA matches |

Rebuild with `python player_profiles/build_profiles.py` (after `python pipeline/build.py`).
Today's build: 5,354 league-season rows for 616 players (1,987 WNBA, 1,653
college, 1,002 FIBA, 93 Unrivaled, 210 Athletes Unlimited, 409 overseas). The first run
downloads about 33 MB of college box scores into `data/raw/`.

### Key columns
- `profile_id`: the ESPN athlete ID for anyone who has played in the WNBA.
  Players who never did get a league-prefixed ID, e.g. `au:taj-cole`.
- `timeline_year` + `timeline_order` sort a career in the order it was played.
  Winter leagues finish before that year's WNBA season, so Unrivaled 2025 and
  overseas 2024-25 both have `timeline_year` 2025 and come before WNBA 2025.
- `stat_basis`: `season_total` (WNBA, AU, overseas) or
  `per_game_x_games_approx` (Unrivaled only publishes per-game numbers, so
  totals are per game × games and can be off slightly from rounding).
- Rates: per game, per 40 minutes (a WNBA game is 40 minutes), TS%, and the
  pipeline's Game Score per 40 for WNBA seasons.

## Things to know before reading the numbers
- **Empty means unknown, not zero.** Overseas we only have games and minutes,
  and for 2024-25 Turkey, China and Australia not even those. Those rows say
  she played there, with `notes` explaining why the numbers are missing.
- **Per-40 numbers don't compare across leagues.** Unrivaled is 3-on-3 on a
  smaller court, and its per-40 scoring runs roughly 1.5 to 2 times the WNBA's. Compare a
  player with herself within one league, or against other players in the same
  league.
- **No TS% for Unrivaled.** A free throw there can be worth 1, 2 or 3 points,
  which breaks the TS% formula.
- **College seasons before 2013-14 are partial.** ESPN's college box scores
  are complete from 2016-17, mostly complete for major-conference teams from
  2013-14, and patchy before that (Breanna Stewart has 14 of UConn's 38 games
  in 2012-13, Candace Parker has no minutes). Those rows say "Partial season"
  in `notes`. College totals include conference and NCAA tournament games, the
  way college stats are usually reported; WNBA rows are regular season only.
- **FIBA rows have no minutes.** FIBA's player page gives games and points,
  rebounds and assists per game for each event, so totals are per game ×
  games and per-40 stays empty. Coverage is the players FIBA could be found
  for (see `player_profiles/fiba.py`), so a missing FIBA row does not prove
  she never played for her country. The year is FIBA's event year, so
  qualifiers played in windows over two years carry the tournament's year
  (EuroBasket 2027 qualifiers from November 2026 show as 2027).

### FIBA links
FIBA pages were found for 168 WNBA players (every player with 500+ WNBA
minutes plus every player without US college history was searched); 134 have
senior national-team events, 1,002 event rows in all. Every link was checked
by birth date: all 134 FIBA birth dates equal ours. Spot checks against FIBA's
pages: Breanna Stewart's 2026 World Cup (6 games, 12.8 points) and A'ja
Wilson's Paris 2024 Olympics (6 games, 18.7 points).
- **Athletes Unlimited has no team** because teams are re-drafted every week.
  `points` is basketball points, not AU's leaderboard score.

## How names are linked
Unrivaled and AU give names, not IDs. A name links to a WNBA player only if it
matches exactly after removing accents and punctuation (Azurá Stevens = Azura
Stevens). Nicknames and name changes are never guessed in code: they go in
`name_overrides.csv` and only count once `approved_on` is filled in. Overseas
rows already carry ESPN IDs, and Li Yueru's two IDs are merged with
`pipeline/id_merges.csv` like everywhere else.

Matching results: Unrivaled 64 of 65 players linked (Kiki Jefferson has never
played a WNBA regular-season game). AU 79 of 127 linked, 47 never played in the
WNBA, and 1 waits for approval (Kiki Harrigan).

### College links
ESPN uses one ID for college and pro for players who started college around
2016 or later, so most links are by ID. Older players had a separate college
ID; for them, a college player with exactly the same name whose college career
ended within 8 seasons before her first WNBA season is linked, but only when
exactly one player fits. 423 of 563 WNBA players have college seasons. Most of
the rest are international players, or veterans whose college years are before
ESPN's data. `college_review.csv` lists 7 players with two same-name college
candidates (not linked) and 2 old IDs ESPN reused for different people
(dropped).

Checked against official season totals: Caitlin Clark 2023-24 (39 games, 1,234
points), Breanna Stewart 2015-16 (37 games, 716) and Sabrina Ionescu 2018-19
(38 games, 755).

## Inputs (`inputs/`)
Copies of the hand-collected files from the project data library, documented in
detail there: `unrivaled_player_stats_2025-2026.csv`,
`athletes_unlimited_player_stats_2022-2026.csv`,
`offseason_overseas_stints_2024-2026.csv`, `wnba_player_birthdates.csv`.
The WNBA data comes from `data/clean/player_seasons.parquet`.
