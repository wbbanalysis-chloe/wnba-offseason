"""Build the single input file for the BSAN 6030 breakout project.

Professor Tao's rules ask for ONE CSV that the notebook reads and cleans. The breakout
question needs many seasons, and the source publishes one file per season, so this
script only STACKS the twelve raw season files (2015-2026) into one CSV. It does no
cleaning, filtering, renaming or type conversion: every value is read and written as
the original text, so the notebook sees exactly what the source published.

Source: sportsdataverse wehoop project, ESPN WNBA player box scores
  https://github.com/sportsdataverse/sportsdataverse-data/releases/tag/espn_wnba_player_boxscores
  files player_box_2015.csv ... player_box_2026.csv

The 2026 file has 11 extra shot-chart columns (sc_*); earlier seasons leave them blank.

Run:  python bsan6030_breakout/build_input_csv.py <folder with the downloaded season CSVs>
"""

import sys
from pathlib import Path

import pandas as pd

SEASONS = range(2015, 2027)
OUT = Path(__file__).resolve().parent / "wnba_player_box_2015-2026.csv"


def main(src: Path) -> None:
    # dtype=str + keep_default_na=False: keep every cell as its original text.
    frames = [pd.read_csv(src / f"player_box_{y}.csv", dtype=str, keep_default_na=False)
              for y in SEASONS]
    stacked = pd.concat(frames, ignore_index=True)   # union of columns, in first-seen order
    stacked.to_csv(OUT, index=False)
    print(f"Wrote {len(stacked):,} rows x {stacked.shape[1]} columns to {OUT.name}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
