"""One-off: turn saved FIBA player pages into inputs/fiba_national_team.csv.

The pages were fetched with a scraping service (fiba.basketball can't be read
from the build machine), and saved as JSON: a list of
{"url": ".../players/<fiba_id>", "markdown": "...", "birthDate": "YYYY-MM-DD"}.
This script only parses those saved pages; it does not fetch anything.

Run: python player_profiles/collect_fiba.py <pages.json> <candidates.csv>
  candidates.csv has espn_athlete_id, player_name, fiba_id (see fiba.py, step 1).
"""

import json
import re
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from player_profiles.fiba import FIBA_CSV, parse_profile_markdown  # noqa: E402

DOB_CSV = Path(__file__).resolve().parent / "inputs" / "wnba_player_birthdates.csv"


def main(pages_path, candidates_path):
    pages = json.loads(Path(pages_path).read_text())
    cand = pd.read_csv(candidates_path, dtype={"espn_athlete_id": str, "fiba_id": str})
    cand = cand.dropna(subset=["fiba_id"])
    cand["fiba_id"] = cand["fiba_id"].astype(float).astype(int).astype(str)
    dob = pd.read_csv(DOB_CSV, dtype={"athlete_id": str}).set_index("athlete_id")["date_of_birth"]

    by_id = {re.search(r"/players/(\d+)", p["url"]).group(1): p for p in pages}
    rows, missing = [], []
    for _, c in cand.iterrows():
        page = by_id.get(c["fiba_id"])
        if page is None:
            missing.append(c["player_name"])
            continue
        fiba_dob = page.get("birthDate") or ""
        for r in parse_profile_markdown(page["markdown"]):
            rows.append({
                "espn_athlete_id": c["espn_athlete_id"],
                "player_name": c["player_name"],
                "fiba_id": c["fiba_id"],
                "fiba_birth_date": fiba_dob,
                "dob_match": fiba_dob == dob.get(c["espn_athlete_id"], ""),
                **r,
            })
    out = pd.DataFrame(rows)
    out.to_csv(FIBA_CSV, index=False)
    print(f"{len(out)} event rows for {out['espn_athlete_id'].nunique()} players; "
          f"{(~out['dob_match']).sum()} rows with a birth-date mismatch; pages missing: {missing}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
