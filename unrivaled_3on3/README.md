# Which WNBA players thrive in Unrivaled's 3-on-3 format?

*Chloe Barroukh · December 2026 · Python (pandas, matplotlib)*

Unrivaled is a winter 3-on-3 league for WNBA players. The court is smaller, there are fewer teammates to share the ball, and the game is faster. So a WNBA star isn't automatically an Unrivaled star, and a WNBA role player might shine with more space. This analysis asks: **can you tell from a player's WNBA season who will do better, or worse, in Unrivaled?** That's the question a player selection team faces every fall when it decides whom to invite.

## Findings

I compared 74 player-seasons (52 players) from Unrivaled's first two seasons, 2025 and 2026, with each player's WNBA season just before.

1. **Position doesn't predict who thrives.** Guards moved +0.2 percentile points on average and forwards/centers −0.3, and about the same share of each group ranked higher in Unrivaled (43% vs. 44%).
2. **WNBA level is a fair guide.** A player's WNBA production and her Unrivaled production line up with a correlation of 0.57: better WNBA players are usually better Unrivaled players, with a lot of spread.
3. **Beating your WNBA level in Unrivaled doesn't repeat.** For the 22 players with two qualifying seasons, the correlation between their 2025 and 2026 "rank change" is 0.01, which is no relationship at all. Courtney Williams went from +33 to −51; Arike Ogunbowale from −73 to +17.

**Takeaway for player selection:** invite mainly on WNBA production, don't favor a position, and don't treat one strong or weak Unrivaled season (about 14 games) as proof that someone is or isn't a "3-on-3 player".

![WNBA rank vs. Unrivaled rank](figures/fig1_wnba_vs_unrivaled_rank.png)

*Each dot is one player in one Unrivaled season. Dots above the dashed line ranked higher among Unrivaled players than they did in the WNBA. Guards (blue) and forwards/centers (orange) fall on both sides.*

![Rank change by position](figures/fig2_rank_change_by_position.png)

![Rank change in 2025 vs. 2026](figures/fig3_repeat_across_seasons.png)

*If thriving in 3-on-3 were a lasting skill, the dots would run from bottom left to top right. They don't.*

## Method

- **Data.** Unrivaled per-game stats for 2025 and 2026 from the league's official stats pages, and WNBA regular-season totals for 2024 and 2025 summed from ESPN box scores (sportsdataverse wehoop). Each Unrivaled season is paired with the WNBA season that ended just before it.
- **Cleaning** (all in the notebook, with row counts at each step): Unrivaled per-game averages are turned into season totals so both leagues are on the same basis; names are matched without accents ("Azurá Stevens" = "Azura Stevens"); players need at least 100 Unrivaled minutes and 200 WNBA minutes. 432 raw rows → 93 Unrivaled player-seasons → 92 with a WNBA season before → 74 with enough minutes.
- **Measure.** Game Score per 40 minutes (John Hollinger's one-number summary of a box score, scaled to a 40-minute game). Unrivaled games score about twice as high, so raw numbers can't be compared across leagues. Instead, each player gets a **percentile rank** among the same group of Unrivaled players, once on her WNBA numbers and once on her Unrivaled numbers. **Rank change** = Unrivaled rank − WNBA rank; positive means she thrived in 3-on-3. Effective field goal % is a second measure.

Every choice and the alternatives I considered are logged in [`docs/decisions.md`](../docs/decisions.md).

## Limitations

- **Small sample:** two seasons, about 14 games each. Gaps of a few percentile points between groups are well within chance.
- **Ranks are relative:** a rank change says how a player did against other Unrivaled players, not whether she improved as a player.
- **Unrivaled stats are rounded per-game averages**, and Unrivaled free throws work differently (one shot worth 1, 2 or 3 points), so Game Score isn't a perfect match across leagues.
- **Position is ESPN's label** (G, F, C) and misses playing style.
- **Not causal:** teammates, role on an Unrivaled team, health and timing all play a part.

## Files and how to run

| File | What it is |
|---|---|
| [`unrivaled_3on3_analysis.ipynb`](unrivaled_3on3_analysis.ipynb) | The full analysis: question, cleaning, summary table, charts, conclusion |
| `unrivaled_wnba_stats_2024-2026.csv` | The raw input (432 rows; one row = one player in one league-season). The notebook reads it unchanged |
| `build_input_csv.py` | How the input file was stacked from its two sources. Not needed to run the notebook |
| `figures/` | The charts above, saved by the notebook |

Open the notebook in Jupyter, VS Code or [Google Colab](https://colab.research.google.com/github/wbbanalysis-chloe/wnba-offseason/blob/main/unrivaled_3on3/unrivaled_3on3_analysis.ipynb) and run all cells. It needs Python 3 with `pandas` and `matplotlib`. In Colab, the notebook reads the CSV straight from this repository if it isn't uploaded.

## Sources

- Unrivaled player stats: https://www.unrivaled.basketball/stats/player?season=2025 and https://www.unrivaled.basketball/stats/player?season=2026 (collected November 16, 2026)
- WNBA box scores: sportsdataverse wehoop (ESPN data), https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/espn_wnba_player_boxscores
- Game Score: https://www.basketball-reference.com/about/glossary.html

## About this project

Built by Chloe Barroukh, who chose the question and made every analysis decision. It started as a class project in Loyola Marymount University's MS in Business Analytics program and was expanded into a portfolio piece. I used an AI assistant to help write and check the Python code, to lay out options for design decisions, and to draft and edit the written explanations; I reviewed every output against the source data.
