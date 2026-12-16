"""Build unrivaled_role/wnba_salaries_2024-2026.csv from Her Hoop Stats salary cap sheets.

Source: the Her Hoop Stats WNBA Salary Cap Database, one page per team per season,
e.g. https://herhoopstats.com/salary-cap-sheet/wnba/team/2025/atlanta-dream-.../
The pages were saved as markdown (one file per team-season, first line names the URL)
on 2026-12-16 into data/raw/herhoopstats_salary/, which git ignores like all raw data.

What this script keeps: for each team-season page, the column for THAT season only
(a 2025 page also shows future years, which are contracts, not money paid in 2025).

Things worth knowing (also in docs/decisions.md, 2026-12-16):
- Values are CAP HITS, not base salary. A player signed mid-season shows a prorated
  amount, and a waived player's hit stays on the team that waived her.
- A player on two teams in one season gets one row with the hits added up.
- Non-money cells (UFA, Reserved, Full Susp, Developmental, blank ...) mean she had no
  cap hit with that team that season, so they're skipped.
- 2026 only: how each player signed for 2026 ("UFA", "RFA", "Reserved", "Core", "Rookie",
  "Hardship", "7D" ...), from the "2026 Signing" column of the all-players page
  (https://herhoopstats.com/salary-cap-sheet/wnba/players/, saved as players_2026.md).
  The 2024 and 2025 pages have no such column, so `signing` is blank for those years.
- Each cell packs three numbers together, e.g. "$214,46614.2%14.2%" = $214,466, 14.2%
  of the cap, 14.2% of team salary. The regex reads the dollar part by its comma
  groups, so "$214,466" stops before the "14.2%".

Run: python unrivaled_role/build_salaries.py
"""

import re
import sys
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
PAGES_DIR = REPO_ROOT / "data" / "raw" / "herhoopstats_salary"
OUT = Path(__file__).resolve().parent / "wnba_salaries_2024-2026.csv"

# Salary cap per season, from the "Key CBA Numbers" block of the same pages.
SALARY_CAP = {2024: 1_463_200, 2025: 1_507_100, 2026: 7_000_000}

MONEY = re.compile(r"^\$(\d{1,3}(?:,\d{3})*)\d+\.\d%")
PLAYER = re.compile(r"^\[(?P<name>[^\]]+)\]\((?P<url>https://herhoopstats\.com/stats/wnba/player/[^)]+)\)")


def parse_page(path):
    """Rows (season, team, player_name, hhs_url, cap_hit, source_url) from one saved page."""
    text = path.read_text()
    source_url = re.search(r"<!-- source: (\S+) -->", text).group(1)
    season = int(path.stem[:4])
    team = path.stem[5:]
    header = f"| Player | {season} |"
    start = text.index(header)
    rows = []
    # Skip the header and the |---| line; player rows start with "| [Name](link)".
    for line in text[start:].splitlines()[2:]:
        if not line.startswith("| ["):
            break
        cells = [c.strip() for c in line.split("|")]
        player = PLAYER.match(cells[1])
        money = MONEY.match(cells[2])
        if money is None:
            continue
        rows.append(
            {
                "season": season,
                "team": team,
                "player_name": player.group("name"),
                "hhs_url": player.group("url"),
                "cap_hit": int(money.group(1).replace(",", "")),
                "source_url": source_url,
            }
        )
    return rows


def parse_signings(path):
    """hhs_url -> 2026 signing type, from the saved all-players page."""
    text = path.read_text()
    start = text.index("| Player | 2026 Salary | 2026 Signing |")
    signings = {}
    for line in text[start:].splitlines()[2:]:
        if not line.startswith("| ["):
            break
        cells = [c.strip() for c in line.split("|")]
        signings[PLAYER.match(cells[1]).group("url")] = cells[3]
    return signings


def build(pages_dir=PAGES_DIR):
    # Team pages are named <season>_<team>.md; players_2026.md is the all-players page.
    pages = sorted(Path(pages_dir).glob("20*_*.md"))
    if not pages:
        sys.exit(f"No saved pages in {pages_dir}. See the docstring for where they come from.")
    stints = pd.DataFrame([row for page in pages for row in parse_page(page)])
    # One row per player-season; the Her Hoop Stats player URL is the stable key.
    salaries = (
        stints.groupby(["season", "hhs_url"], as_index=False)
        .agg(
            player_name=("player_name", "first"),
            cap_hit=("cap_hit", "sum"),
            teams=("team", lambda t: ";".join(sorted(set(t)))),
            source_urls=("source_url", lambda u: " ".join(sorted(set(u)))),
        )
        .sort_values(["season", "cap_hit"], ascending=[True, False])
    )
    salaries["cap_share"] = salaries["cap_hit"] / salaries["season"].map(SALARY_CAP)
    signings = parse_signings(Path(pages_dir) / "players_2026.md")
    is_2026 = salaries["season"] == 2026
    salaries.loc[is_2026, "signing"] = salaries.loc[is_2026, "hhs_url"].map(signings)
    return stints, salaries


def main():
    stints, salaries = build()
    salaries.to_csv(OUT, index=False)
    print(f"Pages read: {stints['source_url'].nunique()}  team-stint rows: {len(stints)}")
    print(f"Wrote {len(salaries)} player-seasons to {OUT.relative_to(REPO_ROOT)}")
    print(salaries.groupby("season").agg(players=("hhs_url", "size"), total=("cap_hit", "sum")))
    print("2026 signing types:", salaries["signing"].value_counts(dropna=False).to_dict())


if __name__ == "__main__":
    main()
