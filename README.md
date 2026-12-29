# WNBA and Unrivaled analytics

Chloe Barroukh's basketball analytics portfolio, built in Python (pandas, statsmodels) with a Next.js site on top.

**Live site: https://wnba-offseason.vercel.app**

## The analyses

| Page | Question | Code and data |
|---|---|---|
| [Does the winter make the summer?](https://wnba-offseason.vercel.app/offseason-study) | Does where a WNBA player spends her offseason (Unrivaled, Athletes Unlimited, overseas or resting) change her next season? | `notebooks/study1_analysis.ipynb`, `data/study1/` |
| [A Game Score built for the WNBA](https://wnba-offseason.vercel.app/wnba-game-score) | What happens if Hollinger's Game Score weights are refit on WNBA data? | `pipeline/wnba_game_score.py` |
| [Who breaks out in 2027?](https://wnba-offseason.vercel.app/breakout-2027) | Can box scores alone flag the players about to make a big jump? | `analysis/breakout.py`, `notebooks/breakout_2027.ipynb`, `data/breakout/` |
| [Who thrives in 3-on-3?](https://wnba-offseason.vercel.app/unrivaled-3on3) | Can a player's WNBA season tell you who will do better in Unrivaled's format? | `unrivaled_3on3/` |
| [Unrivaled and the next WNBA contract](https://wnba-offseason.vercel.app/unrivaled-pay-role) | Does an Unrivaled spot lead to a bigger WNBA role or paycheck? | `unrivaled_role/` |

The site also has a [player lookup](https://wnba-offseason.vercel.app/players) for every Unrivaled player's WNBA season before and after each Unrivaled winter.

Every choice that shapes a result (metric definitions, inclusion rules, joins) is logged with the alternatives considered in [`docs/decisions.md`](docs/decisions.md).

## Running it

- Data pipeline: `pip install -r requirements.txt`, then `python pipeline/build.py` and `pytest`.
- Site: see [`web/README.md`](web/README.md). Every merge to `main` redeploys the live site on Vercel.
