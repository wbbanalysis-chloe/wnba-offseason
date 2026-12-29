import type { Metadata } from "next";
import { ArticleHeader, Caveat, Figure, KeyNumbers, Section, SourceLinks } from "@/components/Article";
import { REPO_FILES } from "@/lib/projects";

export const metadata: Metadata = {
  title: "A Game Score built for the WNBA · Chloe Barroukh",
  description:
    "Hollinger's Game Score uses NBA weights picked by judgment. I refit the weights on twelve seasons of WNBA box scores and tested them on seasons the fit never saw.",
};

// Numbers are typed in from docs/decisions.md (2026-12-02 entry), pipeline/wnba_game_score_weights.csv
// and the build outputs (validation, top 20 for 2026). Ranks use players with 200+ minutes.
const validation = [
  { test: "Share of a player's game plus/minus explained, vs her teammates (R²)", hollinger: "0.117", wnba: "0.146" },
  { test: "Correlation of a team's average score with its point margin", hollinger: "0.835", wnba: "0.885" },
  { test: "Correlation with the same player's next season (per 40)", hollinger: "0.753", wnba: "0.745" },
];

const top10 = [
  { name: "A'ja Wilson", wnba: 18.13, hollinger: 1 },
  { name: "Jessica Shepard", wnba: 16.42, hollinger: 14 },
  { name: "Alyssa Thomas", wnba: 15.8, hollinger: 23 },
  { name: "Caitlin Clark", wnba: 15.69, hollinger: 5 },
  { name: "Aliyah Boston", wnba: 15.52, hollinger: 6 },
  { name: "Jackie Young", wnba: 15.35, hollinger: 11 },
  { name: "Olivia Miles", wnba: 14.76, hollinger: 8 },
  { name: "Nneka Ogwumike", wnba: 14.63, hollinger: 13 },
  { name: "Paige Bueckers", wnba: 14.6, hollinger: 7 },
  { name: "Courtney Vandersloot", wnba: 14.28, hollinger: 40 },
];

export default function WnbaGameScore() {
  return (
    <article className="max-w-3xl space-y-10 leading-relaxed">
      <ArticleHeader
        eyebrow="Metric design · WNBA box scores 2015-2026 · December 2026"
        title="A Game Score built for the WNBA"
        lede={
          <p>
            Game Score is the most common one-number box score summary, but its weights were picked by hand for the
            NBA in the 2000s and never fit to data or retuned for the WNBA. I refit them on twelve seasons of WNBA
            games and tested the result on seasons the fit never saw.
          </p>
        }
      />

      <KeyNumbers
        items={[
          { value: "0.885", label: "correlation with team point margin on unseen seasons (Hollinger: 0.835)" },
          { value: "51,404", label: "WNBA regular-season player-games used to fit the weights, 2015-2026" },
          { value: "46%", label: "2-point shooting a player now needs to break even (Hollinger: 29%)" },
        ]}
      />

      <Section title="The problem">
        <p>
          In John Hollinger&apos;s Game Score, a made 2 is worth +1.7 and a miss −0.7. That means a player comes out
          ahead shooting just 29% on 2s, so the score rewards volume shooting. The other weights (0.7 for an
          offensive rebound, 0.3 for a defensive one) are round numbers chosen by judgment. No public source had
          derived and tested Game Score weights on WNBA data.
        </p>
      </Section>

      <Section title="How I built it">
        <ul className="list-disc space-y-2 pl-5">
          <li>
            <strong>Shots use possession math, recomputed each season.</strong> A made 2 is worth 2 minus the
            league&apos;s points per possession that year, and a miss costs what the possession was worth, less the
            chance of an offensive rebound. WNBA scoring rose from 0.97 points per possession in 2015 to 1.06 in 2026,
            so the shot values move with the league, like the yearly constants in PER.
          </li>
          <li>
            <strong>Every other weight comes from the data.</strong> I regressed each player&apos;s game plus/minus
            on her box score counts and minutes, with team-season fixed effects so each player is compared only to
            her own teammates, and standard errors clustered by game.
          </li>
          <li>
            <strong>Tested out of sample.</strong> The weights were first fit on 2015-2022 and checked on 2023-2026,
            then refit on all twelve seasons for the final version.
          </li>
          <li>
            <strong>Versioned, not frozen.</strong> Fitting one season at a time showed most weights are stable, but
            the value of an assist has drifted down about 0.02 a year. The recipe stays fixed, and the weights get a
            refit only on a stated schedule (every five seasons is the suggestion), labeled as a new version.
          </li>
        </ul>
        <Figure
          src="/figures/wnba-game-score/fig1_weights.png"
          alt="Dot plot comparing Hollinger and WNBA Game Score weights. Made shots are worth less in the WNBA version (made 2: 0.94 vs 1.7; made 3: 1.94 vs 2.7); defensive rebounds and assists are worth more (0.67 vs 0.3, 1.03 vs 0.7); offensive rebounds, blocks and fouls count less; steals and turnovers barely change."
          caption="Points of Game Score per event. Shot values shown for 2026; they reset each season from league averages."
        />
      </Section>

      <Section title="Does it work better?">
        <p>On the four seasons the first fit never saw (2023-2026):</p>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-neutral-300 text-neutral-500">
              <tr>
                <th className="py-2 pr-4 font-medium">Test</th>
                <th className="py-2 pr-4 text-right font-medium">Hollinger</th>
                <th className="py-2 text-right font-medium">WNBA version</th>
              </tr>
            </thead>
            <tbody>
              {validation.map((r) => (
                <tr key={r.test} className="border-b border-neutral-100">
                  <td className="py-2 pr-4">{r.test}</td>
                  <td className="py-2 pr-4 text-right tabular-nums">{r.hollinger}</td>
                  <td className="py-2 text-right tabular-nums font-semibold">{r.wnba}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <ul className="list-disc space-y-2 pl-5">
          <li>
            The WNBA version tracks what happens on the court better, both for individual players and for teams.
          </li>
          <li>
            It is about as stable from one season to the next as Hollinger&apos;s, so the gain doesn&apos;t come from
            adding noise.
          </li>
          <li>
            A leave-one-season-out check found no systematic over-rating of high-assist or high-usage players (p =
            0.48 and 0.89). Turnover-heavy players do slightly worse on the court than their score says (p = 0.02,
            clear in only 1 of 12 seasons), which I logged for a future check.
          </li>
        </ul>
      </Section>

      <Section title="The 2026 leaderboard">
        <p>
          The top of the list barely moves, but efficient passers and rebounders who don&apos;t shoot much climb a
          long way. Jessica Shepard goes from 14th to 2nd and Alyssa Thomas from 23rd to 3rd.
        </p>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-neutral-300 text-neutral-500">
              <tr>
                <th className="py-2 pr-4 font-medium">Rank</th>
                <th className="py-2 pr-4 font-medium">Player</th>
                <th className="py-2 pr-4 text-right font-medium">WNBA Game Score per 40</th>
                <th className="py-2 text-right font-medium">Hollinger rank</th>
              </tr>
            </thead>
            <tbody>
              {top10.map((p, i) => (
                <tr key={p.name} className="border-b border-neutral-100">
                  <td className="py-2 pr-4 tabular-nums">{i + 1}</td>
                  <td className="py-2 pr-4">{p.name}</td>
                  <td className="py-2 pr-4 text-right tabular-nums">{p.wnba.toFixed(1)}</td>
                  <td className="py-2 text-right tabular-nums text-neutral-500">{p.hollinger}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="text-xs text-neutral-500">2026 regular season, players with 200+ minutes.</p>
      </Section>

      <Section title="Choices I rejected">
        <ul className="list-disc space-y-2 pl-5">
          <li>
            <strong>Letting the regression set shot values too.</strong> A made 2 came out at only 0.77, which put
            efficient scorers like Kelsey Mitchell (55% on 2s, 45% on 3s in 2026) far too low.
          </li>
          <li>
            <strong>Possession-math rebounds and Hollinger&apos;s assist weight.</strong> Both did worse on the
            held-out seasons.
          </li>
          <li>
            <strong>Tweaking the formula to move particular players.</strong> That would be tuning to opinion, not
            data.
          </li>
        </ul>
      </Section>

      <Caveat>
        <p>
          Box scores barely see defense. The 2026 champion Golden State Valkyries outscored opponents by 7.1 points a
          game, but their box scores predict only +2.2, the biggest miss of any team, and Hollinger&apos;s score
          misses them just as badly. Plus/minus also depends on lineups, and some weights likely pick up credit for
          things that come with a stat (team defense with defensive rebounds, ball movement with assists). I built
          this after seeing my offseason study&apos;s main result, so there it&apos;s a secondary check, and it gave
          the same answer. Blending in adjusted plus/minus, as Box Plus/Minus does, is the next step.
        </p>
      </Caveat>

      <SourceLinks
        links={[
          { href: `${REPO_FILES}/pipeline/wnba_game_score.py`, label: "Code" },
          { href: `${REPO_FILES}/pipeline/wnba_game_score_weights.csv`, label: "Weights (version 1)" },
          { href: `${REPO_FILES}/docs/decisions.md`, label: "Decision log" },
        ]}
      />
    </article>
  );
}
