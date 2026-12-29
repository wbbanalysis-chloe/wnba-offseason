import type { Metadata } from "next";
import { ArticleHeader, Caveat, Figure, KeyNumbers, Section, SourceLinks } from "@/components/Article";
import { REPO_FILES } from "@/lib/projects";

export const metadata: Metadata = {
  title: "Who breaks out in 2027? · Chloe Barroukh",
  description:
    "A WNBA breakout-player forecast for 2027, built from box scores alone and tested on every season since 2019.",
};

// Numbers are typed in from docs/decisions.md (2026-12-07 breakout entries) and data/breakout/:
// candidates_2027.csv, backtest.csv, mip_check.csv, context_rates.csv. Main measure: WNBA Game Score,
// 200-minute floor.
const modelTop10 = [
  { name: "Jordan Harrison", team: "Portland Fire" },
  { name: "Kyara Linskens", team: "Phoenix Mercury" },
  { name: "Dorka Juhasz", team: "Minnesota Lynx" },
  { name: "Aneesah Morrow", team: "Connecticut Sun / Toronto Tempo" },
  { name: "Mai Yamamoto", team: "Las Vegas Aces" },
  { name: "Mackenzie Holmes", team: "Seattle Storm" },
  { name: "Marine Fauthoux", team: "New York Liberty" },
  { name: "Aziaha James", team: "Dallas Wings" },
  { name: "Hailey Van Lith", team: "Connecticut Sun" },
  { name: "Cheyenne Parker-Tyus", team: "Las Vegas Aces" },
];

const checklistTop10 = [
  { name: "Carla Leite", team: "Portland Fire" },
  { name: "Natasha Mack", team: "Phoenix Mercury" },
  { name: "Jordan Harrison", team: "Portland Fire" },
  { name: "Mackenzie Holmes", team: "Seattle Storm" },
  { name: "Olivia Nelson-Ododa", team: "Connecticut Sun" },
  { name: "Dominique Malonga", team: "Seattle Storm" },
  { name: "Nyara Sabally", team: "Toronto Tempo" },
  { name: "NaLyssa Smith", team: "Las Vegas Aces" },
  { name: "Awak Kuier", team: "Dallas Wings" },
  { name: "Aneesah Morrow", team: "Connecticut Sun / Toronto Tempo" },
];

const onBoth = new Set(["Jordan Harrison", "Mackenzie Holmes", "Aneesah Morrow"]);

function Ranking({ title, note, players }: { title: string; note: string; players: { name: string; team: string }[] }) {
  return (
    <div className="space-y-2">
      <h3 className="font-semibold">{title}</h3>
      <p className="text-xs text-neutral-500">{note}</p>
      <ol className="space-y-1 text-sm">
        {players.map((p, i) => (
          <li key={p.name} className="flex gap-3">
            <span className="w-5 shrink-0 text-right tabular-nums text-neutral-400">{i + 1}</span>
            <span className={onBoth.has(p.name) ? "font-semibold" : ""}>
              {p.name}
              <span className="block text-xs font-normal text-neutral-500">{p.team}</span>
            </span>
          </li>
        ))}
      </ol>
    </div>
  );
}

const mipWinners = [
  { season: 2026, name: "Jessica Shepard", caught: true },
  { season: 2025, name: "Veronica Burton", caught: true },
  { season: 2024, name: "DiJonai Carrington", caught: false, why: "gains mostly on defense" },
  { season: 2023, name: "Satou Sabally", caught: true },
  { season: 2022, name: "Jackie Young", caught: false, why: "efficiency gain from an already good rank" },
  { season: 2021, name: "Brionna Jones", caught: false, why: "efficiency gain from an already good rank" },
  { season: 2020, name: "Betnijah Laney-Hamilton", caught: true },
  { season: 2019, name: "Leilani Mitchell", caught: true },
  { season: 2018, name: "Natasha Howard", caught: true },
  { season: 2017, name: "Jonquel Jones", caught: true },
  { season: 2016, name: "Elizabeth Williams", caught: true },
];

export default function Breakout2027() {
  return (
    <article className="max-w-3xl space-y-10 leading-relaxed">
      <ArticleHeader
        eyebrow="Prediction · WNBA box scores 2015-2026 · December 2026"
        title="Who breaks out in 2027?"
        lede={
          <p>
            Using WNBA box scores alone, I ranked who is most likely to make a big jump next season, two ways. Jordan
            Harrison, Mackenzie Holmes and Aneesah Morrow make the top 10 both ways. Tested on past seasons, the rankings find
            breakouts about three times as often as random picks, but most named players still won&apos;t break out.
          </p>
        }
      />

      <KeyNumbers
        items={[
          { value: "7 of 80", label: "past top-10 picks that broke out (random picks: about 2)" },
          { value: "8 of 11", label: "Most Improved Player winners, 2016-2026, that the breakout rule catches" },
          { value: "39", label: "breakouts found from 2016 to 2026" },
        ]}
      />

      <Section title="What counts as a breakout">
        <p>
          &ldquo;Breakout&rdquo; needs a definition before anything can be predicted. A season counts when all three
          hold:
        </p>
        <ul className="list-disc space-y-2 pl-5">
          <li>
            Her season total of the{" "}
            <a href="/wnba-game-score" className="underline">
              WNBA Game Score
            </a>{" "}
            per team game jumps by at least the 95th percentile of all year-over-year changes (3.96 points).
          </li>
          <li>She finishes in the league&apos;s top 40.</li>
          <li>
            She isn&apos;t a former star coming back. That means she was never top 10, and wasn&apos;t a top-20
            player who missed much of the season before. This keeps out Caitlin Clark and Breanna Stewart returning
            from injury in 2026, and keeps in Jessica Shepard, the 2026 Most Improved Player.
          </li>
        </ul>
        <p>
          Recent examples: Veronica Burton (86th to 7th) and Gabby Williams in 2025, and Shepard (28th to 3rd) and
          Carla Leite in 2026. Rookies can&apos;t be predicted this way, because they have no WNBA season to start
          from.
        </p>
      </Section>

      <Section title="Two ways to rank candidates">
        <p>Candidates played 200+ minutes in 2026 and meet the &ldquo;not a former star&rdquo; rule.</p>
        <ul className="list-disc space-y-2 pl-5">
          <li>
            <strong>Model:</strong> a logistic regression on last season&apos;s Game Score per 40, share of team
            minutes, age, true shooting, games played, seasons in the league and minutes.
          </li>
          <li>
            <strong>Checklist:</strong> under 12% of team minutes and age 29 or younger, ranked by Game Score per 40.
            I picked these cutoffs after looking at every season, so its test results flatter it.
          </li>
        </ul>
        <p>
          To test them honestly, for each season from 2019 to 2026 the model was fit only on the seasons before and
          asked for a top 10.
        </p>
        <Figure
          src="/figures/breakout/fig1_backtest.png"
          alt="Bar chart: the model's top-10 picks included 7 actual breakouts out of 80, the checklist 6, and random picks about 2."
          caption="Rolling backtest, 2019-2026. Each season, each method names 10 players; 80 picks in all."
        />
        <p>
          That is three to four times chance, but only about one in eleven named players breaks out. The model&apos;s
          probabilities also run high, so read the order, not the percentages.
        </p>
      </Section>

      <Section title="The 2027 lists">
        <p>
          <strong>Bold</strong> players are on both lists.
        </p>
        <div className="grid gap-8 sm:grid-cols-2">
          <Ranking
            title="Model top 10"
            note="Leans on players with strong per-minute numbers in small roles."
            players={modelTop10}
          />
          <Ranking
            title="Checklist top 10"
            note="Young players in limited minutes, ranked by Game Score per 40."
            players={checklistTop10}
          />
        </div>
        <p className="text-sm text-neutral-600">
          One player is left off both lists: Chennedy Carter. Excluded by analyst judgment: uncertain 2027 roster
          status.
        </p>
      </Section>

      <Section title="Checking the definition against Most Improved Player">
        <p>
          The rule calls 8 of the last 11 MIP winners breakouts. The three it misses improved in ways a box score
          sees less well.
        </p>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="border-b border-neutral-300 text-neutral-500">
              <tr>
                <th className="py-2 pr-4 font-medium">Season</th>
                <th className="py-2 pr-4 font-medium">MIP winner</th>
                <th className="py-2 font-medium">Breakout by the rule?</th>
              </tr>
            </thead>
            <tbody>
              {mipWinners.map((m) => (
                <tr key={m.season} className="border-b border-neutral-100">
                  <td className="py-2 pr-4 tabular-nums">{m.season}</td>
                  <td className="py-2 pr-4">{m.name}</td>
                  <td className={`py-2 ${m.caught ? "" : "text-neutral-500"}`}>
                    {m.caught ? "Yes" : `No: ${m.why}`}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p>
          Lowering the bar to the 90th or 85th percentile caught no more winners and labeled far more seasons as
          breakouts, so the 95th percentile stayed.
        </p>
      </Section>

      <Section title="Does team context help?">
        <p>I also checked whether a player&apos;s situation predicts a breakout:</p>
        <ul className="list-disc space-y-2 pl-5">
          <li>
            <strong>Expansion teams:</strong> 14% of candidates broke out, against 3% elsewhere, but that is 3 of 21
            players over only two expansion years.
          </li>
          <li>
            <strong>New coach or new team:</strong> no difference.
          </li>
          <li>
            <strong>Teammates missing games:</strong> about 5% against 2 to 3%, but that&apos;s only known after the
            season.
          </li>
        </ul>
        <p>Adding these to the model didn&apos;t improve the backtest, so they stay as analysis, not inputs.</p>
      </Section>

      <Caveat>
        <p>
          Breakouts are rare (one to five a season), so a few hits more or less changes the backtest a lot. The box
          score misses defense, and the forecast can&apos;t see 2027 rosters, injuries or coaching plans, which often
          decide who gets the minutes to break out. Rookies aren&apos;t covered at all. With Hollinger&apos;s Game
          Score instead, the backtest is a little stronger and the 2027 list changes; both versions are in the repo.
        </p>
      </Caveat>

      <SourceLinks
        links={[
          { href: `${REPO_FILES}/notebooks/breakout_2027.ipynb`, label: "Notebook" },
          { href: `${REPO_FILES}/analysis/breakout.py`, label: "Code" },
          { href: `${REPO_FILES}/data/breakout/candidates_2027.csv`, label: "2027 candidates" },
          { href: `${REPO_FILES}/docs/decisions.md`, label: "Decision log" },
        ]}
      />
    </article>
  );
}
