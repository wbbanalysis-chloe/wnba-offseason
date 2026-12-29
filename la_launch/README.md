# Can LA fill Unrivaled's Santa Monica hangar?

*Chloe Barroukh · December 2026 · Python (pandas, statsmodels, matplotlib)*

Unrivaled, the 3-on-3 women's basketball league, moves from a 1,000-seat arena in Miami to the 3,000-seat Barker Hangar in Santa Monica for its 2028 season. This project sizes LA demand for that move with public data and recommends who the league should go after. It's written for Unrivaled's leadership and its ticketing and marketing teams.

It comes in three parts:

1. **What LA crowds tell us** (this folder, now): Sparks home attendance 2015–2026 and every number Unrivaled has published about itself.
2. **Who to target** (next): who lives near Santa Monica (Census) and how much LA searches for Unrivaled compared with Miami (Google Trends).
3. **Seats and revenue** (last): a low / middle / high estimate for a 2028 season in Santa Monica, with every assumption labeled.

Unrivaled doesn't publish ticket sales by game. Every estimate here is labeled as an estimate.

## Part 1 findings

1. **LA demand exists and is growing.** Average Sparks home crowds doubled from about 6,500 in 2023 to about 12,900 in 2026. 3,000 seats is about a quarter of an average Sparks crowd. LA is about 13% above the league average now, down from 1.5–1.7 times the average in 2017–2019, when the Sparks were champions.
2. **LA turns out on weekends.** A Friday-to-Sunday Sparks game drew about **16% more** than a weekday game in the same season against the same opponent (95% range +2% to +32%). Across the league, the weekend bump is about 5%.
3. **The matchup and the names sell, at the moment tickets go on sale.** Only one visiting team clearly lifts crowds: the Fever (82% above normal on the road in 2024, 41% in 2026). Individual stars sitting out barely shows in the crowd, because tickets are bought weeks before anyone knows who will play. Of 247 player checks, 12 looked "significant," about what chance alone gives.

![Sparks vs league](figures/fig1_sparks_vs_league.png)

![Sparks games by day](figures/fig2_sparks_games_by_day.png)

![Fever road draw](figures/fig3_fever_road_draw.png)

**What it means for the launch (so far):** LA has room for 3,000 seats a night. Put the biggest nights on weekends, and put the biggest names in the marketing on the day tickets go on sale. Parts 2 and 3 test this and add who to target.

## Method

- **Data:** every WNBA regular-season game 2015–2026 (sportsdataverse schedules and box scores). All-Star games, the Commissioner's Cup final and out-of-town neutral games are left out; 2020–21 (COVID) is dropped. 2,315 games with attendance remain, including 186 Sparks home games.
- **Weekend and TV effects:** a regression of the log of the crowd on season, weekend, national TV and opponent, on the 83 Sparks home games of 2023–2026. The same model on every arena (1,091 games) is the comparison.
- **Road draw:** each game's crowd ÷ the home team's average that season, averaged over each visitor's road games.
- **Star test:** each visiting player's team's road crowds with and without her, in the same season.

Every choice and the alternatives I considered are logged in [`docs/decisions.md`](../docs/decisions.md) (2026-12-29).

## Limitations

- **Announced attendance** counts tickets distributed, including free ones, as reported by each team.
- **Sellouts hide demand:** a full arena doesn't show how many more wanted in.
- **Summer isn't winter.** Sparks crowds are WNBA-season demand; Unrivaled plays January to March. The January 8, 2027 Unrivaled stop at the Intuit Dome will be the first direct LA test.
- **Not causal.** These are associations from the schedule the league chose.

## Files and how to run

| File | What it is |
|---|---|
| [`la_attendance_analysis.ipynb`](la_attendance_analysis.ipynb) | Part 1 analysis: data checks, trend, weekend and TV effects, road draw, star test, Unrivaled numbers |
| `attendance_games.csv` | One row per WNBA regular-season game 2015–2026 with attendance, local day and time, venue and TV |
| `visitor_players.csv` | 2023–2026: each visiting player in each game and whether she played |
| `unrivaled_public_numbers.csv` | Every number Unrivaled or major outlets have published (attendance, revenue, TV, capacity), with a source link per row |
| `build_attendance.py` | Builds the two attendance files from the box-score data |
| `figures/` | The charts above, saved by the notebook |

Open the notebook in Jupyter, VS Code or [Google Colab](https://colab.research.google.com/github/wbbanalysis-chloe/wnba-offseason/blob/main/la_launch/la_attendance_analysis.ipynb) and run all cells (it needs `pandas`, `statsmodels` and `matplotlib`, and reads only the CSVs in this folder). To rebuild the CSVs: `python pipeline/build.py` (downloads the box scores into `data/raw/`), then `python la_launch/build_attendance.py`. Tests: `pytest tests/test_la_attendance.py`.

## Sources

- WNBA schedules and box scores: [sportsdataverse wehoop-wnba-data](https://github.com/sportsdataverse/wehoop-wnba-data)
- Unrivaled figures: see the `source_url` column of `unrivaled_public_numbers.csv` (Unrivaled's own season recaps, Sports Business Journal, ESPN, Yahoo Sports)
