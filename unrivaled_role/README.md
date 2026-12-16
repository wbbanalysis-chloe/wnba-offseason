# Does an Unrivaled spot lead to a bigger WNBA role, or a bigger paycheck?

*Chloe Barroukh · December 2026 · Python (pandas, statsmodels, matplotlib)*

Unrivaled pays WNBA players to play 3-on-3 in the winter, on national TV. A common claim is that it also helps their WNBA careers. This analysis checks that claim for Unrivaled's first two seasons (2025 and 2026). It compares each Unrivaled player with players who spent the same winter elsewhere (overseas, Athletes Unlimited or resting) and started from the same WNBA role, production and age.

Companion to [Which WNBA players thrive in Unrivaled's 3-on-3 format?](../unrivaled_3on3/README.md)

## Findings

239 player-offseasons (89 with an Unrivaled spot), 2024-25 and 2025-26.

1. **Pay went up.** After an Unrivaled winter, players' share of the WNBA salary cap rose about **1.6 percentage points more** than comparable players' (95% range +0.8 to +2.5; 1.7 in each offseason on its own). For scale, a typical player's cap hit is 5 to 7% of the cap, and 1.6 points of the 2026 cap is about $112,000.
2. **Role barely moved.** Once you compare players from the same starting point, Unrivaled players' minutes share (+0.9 points) and share of games started (+7 points) grew a little more, but both ranges include zero.
3. **Unrivaled picks rising players.** The players who joined Unrivaled for the first time in 2026 were already growing their WNBA roles fast the year *before* they joined (+3.4 points of minutes share, +28 points of games started vs. similar players). Their pay share was *not* already rising faster (+0.6, range includes zero), which makes the pay result harder to explain as selection alone.

**Takeaway:** an Unrivaled spot goes with a bigger next contract, beyond what a player's role, production and age predict. Role growth, on the other hand, looks like something Unrivaled spots, not something it causes. None of this is proof of cause: free-agency timing, agents and team cap room all matter, and the samples are small.

![Adjusted differences](figures/fig1_adjusted_differences.png)

*Blue: how Unrivaled players changed vs. similar players after an Unrivaled winter. Gray: the same comparison for the 2026 newcomers a year before they joined. For roles, the gap was there before Unrivaled; for pay, it wasn't.*

![Salary cap share before and after](figures/fig2_cap_share_before_after.png)

## Method

- **Who:** every player who played in the WNBA both the season before and the season after an offseason, with at least 200 WNBA minutes the season before (the project's usual floor). A player counts as "Unrivaled" if she was on an Unrivaled roster that winter, even if she also played overseas or barely played. Everyone else is the comparison group.
- **Outcomes** (change from the season before to the season after):
  - share of team minutes (her minutes ÷ her team's player minutes while she was on the roster);
  - share of team games started (her starts ÷ her team's games while she was on the roster);
  - share of the salary cap (her cap hit ÷ that season's cap). A share and not dollars, because the 2026 CBA raised the cap from $1.5M to $7M.
- **Comparing like with like:** a regression of each change on the Unrivaled flag plus her starting level of that outcome, her Game Score per 40 the season before, her age and the offseason, with standard errors clustered by player. Without the starting level, regression to the mean makes Unrivaled players (who start with bigger roles) look like they lost ground.
- **Selection check:** the same comparison for the 2026 Unrivaled newcomers over 2024 to 2025, before any of them had played Unrivaled.
- **Sensitivity:** each offseason on its own, and with no minutes floor. The pay result holds in all of them.
- **Free agents vs. free agents (2026):** pay can only change on a new contract, and 2026 had a huge free-agent class under the new CBA. Her Hoop Stats records how each player signed for 2026, so the 2026 comparison is rerun with a control for signing type (+1.6) and among only players who signed a new veteran deal (+2.5, 95% range +0.9 to +4.1). Unrivaled players weren't more often free agents (67% vs 72% signed new veteran deals). 2025 signings aren't recorded, so that year can't be checked this way.

Every choice and the alternatives I considered are logged in [`docs/decisions.md`](../docs/decisions.md) (2026-12-16).

## Limitations

- **Not causal.** The comparison controls for starting role, production and age, nothing else.
- **Cap hits, not paychecks.** Mid-season signings are prorated, and a waived player's hit stays with the team that waived her.
- **Mid-contract players can't change pay in one year**, which pulls every average toward zero for both groups. Checked for 2026 (above), not for 2025.
- **Timing.** WNBA free agency opens during Unrivaled's season, so some contracts were signed before a player's Unrivaled games ended. The spot, not her Unrivaled performance, is what's tested.
- **Small samples:** 89 Unrivaled player-offseasons; 17 newcomers in the selection check.

## Files and how to run

| File | What it is |
|---|---|
| [`unrivaled_role_analysis.ipynb`](unrivaled_role_analysis.ipynb) | The analysis: data, raw comparison, adjusted comparison, selection check, charts, findings |
| `role_table.csv` | The analysis table (339 rows, one per player per offseason). The notebook reads only this |
| `wnba_salaries_2024-2026.csv` | Every WNBA cap hit for 2024, 2025 and 2026 (566 player-seasons), each with the Her Hoop Stats page it came from, plus how each player signed for 2026 |
| `build_salaries.py` | Builds the salary file from saved Her Hoop Stats team cap sheets |
| `build_role_table.py` | Joins the Study 1 table, games started from the box scores, and salaries into `role_table.csv` |
| `figures/` | The charts above, saved by the notebook |

Open the notebook in Jupyter, VS Code or [Google Colab](https://colab.research.google.com/github/wbbanalysis-chloe/wnba-offseason/blob/main/unrivaled_role/unrivaled_role_analysis.ipynb) and run all cells. It needs `pandas`, `statsmodels` and `matplotlib`. To rebuild the tables: `python unrivaled_role/build_salaries.py` (needs the saved cap sheets in `data/raw/herhoopstats_salary/`), then `python unrivaled_role/build_role_table.py` (needs the box scores in `data/raw/`, which `python pipeline/build.py` downloads).

## Sources

- Salaries: the [Her Hoop Stats WNBA Salary Cap Database](https://herhoopstats.com/salary-cap-sheet/wnba/summary/), team cap sheets for 2024, 2025 and 2026, collected December 16, 2026.
- WNBA box scores: sportsdataverse wehoop (ESPN data), https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/espn_wnba_player_boxscores
- Where each player spent each winter: this project's Study 1 table, `data/study1/study1_analysis_table.csv`, built from the hand-compiled offseason assignments.

## About this project

Built by Chloe Barroukh, who chose the question and the outcomes. I used an AI assistant to help write and check the Python code, to lay out options for design decisions, and to draft and edit the written explanations; I reviewed every output against the source data.
