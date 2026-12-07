# Which WNBA players thrive in Unrivaled's 3-on-3 format?

**BSAN 6030 Final Project** · Chloe Barroukh (individual) · Loyola Marymount University

**Business question:** Which kinds of WNBA players do better, and which do worse, in Unrivaled's 3-on-3 format than in the WNBA? Specifically, do guards and forwards/centers differ in how much they rise or fall in Unrivaled compared with their WNBA play? The answer helps Unrivaled's player selection staff decide which WNBA players to invite each winter.

## Files

| File | What it is |
|---|---|
| `FinalProject_Barroukh.ipynb` | The analysis notebook: question and data, cleaning, summary table, charts, conclusion and sources |
| `unrivaled_wnba_stats_2024-2026.csv` | Input data (432 rows; one row = one player in one league-season). The notebook reads it unchanged |
| `build_input_csv.py` | How the input file was put together from its two sources (below). Not needed to run the notebook |
| `README.md` | This file |

## Data sources

The input file stacks two sources into one CSV. Nothing is filtered, matched or cleaned when it is built; all of that happens in the notebook.

- **Unrivaled player stats, 2025 and 2026 seasons** (93 rows, per-game averages), from the league's official stats pages: https://www.unrivaled.basketball/stats/player?season=2025 and https://www.unrivaled.basketball/stats/player?season=2026. Collected November 16, 2026.
- **WNBA regular-season stats, 2024 and 2025** (339 rows, season totals), added up from ESPN box scores in the sportsdataverse wehoop project: https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/espn_wnba_player_boxscores. All-Star games, the Commissioner's Cup final and did-not-play rows are left out, the same rules as the rest of this repository's WNBA data.

## Software

Python 3 with `pandas` and `matplotlib` (tested with Python 3.13, pandas 3, matplotlib 3.11). Any recent Anaconda install or Google Colab has both.

## How to run

1. Keep `unrivaled_wnba_stats_2024-2026.csv` in the same folder as the notebook.
2. Open `FinalProject_Barroukh.ipynb` in Jupyter Notebook, VS Code or Colab.
3. Run everything from scratch: **Kernel → Restart & Run All** (Colab: **Runtime → Restart and run all**).

In Colab, you can also skip uploading the CSV: if the notebook doesn't find the file locally, it reads the same file from this project's public GitHub repository.

## Contribution statement

Individual project; all work by Chloe Barroukh.

## AI-use statement

_To be written at the end of the project._
