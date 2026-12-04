# Did the 2026 FIBA World Cup change how WNBA players performed after the break?

**BSAN 6030 Final Project** · Chloe Barroukh (individual) · Loyola Marymount University

**Business question:** Did playing in the 2026 FIBA Women's Basketball World Cup, compared with resting, change how WNBA players performed after the league's World Cup break (August 31 – September 16, 2026)? The answer helps WNBA front offices and coaching and performance staff plan minutes, recovery and depth around international breaks.

## Files

| File | What it is |
|---|---|
| `FinalProject_Barroukh.ipynb` | The analysis notebook: question and data, cleaning, summary table, charts, conclusion and sources |
| `player_box_2026.csv` | Input data, unchanged from the source: 2026 WNBA player box scores (8,593 rows, 68 columns; one row = one player in one game) |
| `README.md` | This file |

## Data source

- **WNBA player box scores, 2026**, from the sportsdataverse wehoop project (ESPN data): https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/espn_wnba_player_boxscores. File: `player_box_2026.csv`. Downloaded December 4, 2026. No filters; the full file is used as downloaded.
- **World Cup rosters:** the list of current WNBA players on 2026 World Cup rosters is typed into the notebook from WNBA.com, "70 Current and Former WNBA Players to Participate in 2026 FIBA Women's Basketball World Cup" (Sept. 3, 2026): https://www.wnba.com/news/2026-fiba-womens-basketball-world-cup-wnba-rosters

## Software

Python 3 with `pandas` and `matplotlib` (tested with Python 3.13, pandas 3, matplotlib 3.10). Any recent Anaconda install or Google Colab has both.

## How to run

1. Keep `player_box_2026.csv` in the same folder as the notebook.
2. Open `FinalProject_Barroukh.ipynb` in Jupyter Notebook, VS Code or Colab.
3. Run everything from scratch: **Kernel → Restart & Run All** (Colab: **Runtime → Restart and run all**).

In Colab, you can also skip uploading the CSV: if the notebook doesn't find the file locally, it reads the same file from this project's public GitHub repository.

## Contribution statement

Individual project; all work by Chloe Barroukh.

## AI-use statement

_To be written at the end of the project._
