# Who breaks out next? Spotting 2027 WNBA breakout players from box scores

**BSAN 6030 Final Project** · Chloe Barroukh (individual) · Loyola Marymount University

**Business question:** Which WNBA players now in small roles are most likely to become top-40 players next season? The answer helps a WNBA front office (general manager and pro-personnel scouts) sign or trade for likely breakout players while they are still cheap, and tells player-development staff where extra minutes could pay off.

## Files

| File | What it is |
|---|---|
| `FinalProject_Barroukh.ipynb` | The analysis notebook: question and data, cleaning with row counts, pivot table, charts, 2027 list, conclusion, limitations and sources |
| `wnba_player_box_2015-2026.csv` | Input data (67,071 rows, 68 columns; one row = one player in one game, 2015-2026). The notebook reads it unchanged |
| `build_input_csv.py` | How the input file was put together (stacks the 12 season files as they are). Not needed to run the notebook |
| `README.md` | This file |

## Data source

- **WNBA player box scores, 2015-2026**, from ESPN via the sportsdataverse wehoop project: https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/espn_wnba_player_boxscores (files `player_box_2015.csv` to `player_box_2026.csv`). The 12 files are stacked into one CSV with no rows or values changed. Playoffs, All-Star games, the Commissioner's Cup final and did-not-play rows are all still in the file; the notebook removes them.
- The WNBA Game Score weights and league points per possession used in the notebook come from this repository's own WNBA Game Score work (`pipeline/wnba_game_score.py`, `study1/wnba_game_score/README.md`), built from the same box scores.

## Software

Python 3 with `pandas`, `matplotlib` and `statsmodels` (tested with Python 3.13.18, pandas 3.0.5, matplotlib 3.11.2, statsmodels 0.15.0). Anaconda and Google Colab include all three.

## How to run

1. Keep `wnba_player_box_2015-2026.csv` in the same folder as the notebook.
2. Open `FinalProject_Barroukh.ipynb` in Jupyter Notebook, VS Code or Colab.
3. Run everything from scratch: **Kernel → Restart & Run All** (Colab: **Runtime → Restart and run all**). It takes under a minute.

In Colab, you can also skip uploading the CSV: if the notebook doesn't find the file locally, it reads the same file from this project's public GitHub repository.

## Contribution statement

Individual project by Chloe Barroukh. I chose the business question and made every analysis decision: how a "breakout" is defined, the rule for leaving out former stars and the 200-minute floor. I also chose the main measure. The only Game Score in common use was built for the NBA, so rather than use it as is, I designed a WNBA Game Score that adapts it to the women's game, with weights fitted to WNBA games. I reviewed and approved all code and text. AI assistance is described below.

## AI-use statement

I used an AI assistant to help write and check the Python code, to lay out options for my design decisions, and to draft and edit the written explanations. I made all analysis decisions, reviewed every output against the source data, and am responsible for the final analysis and conclusions.
