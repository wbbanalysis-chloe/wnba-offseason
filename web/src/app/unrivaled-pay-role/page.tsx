import type { Metadata } from "next";
import Link from "next/link";
import { ArticleHeader, Caveat, Figure, KeyNumbers, Section, SourceLinks } from "@/components/Article";
import { REPO_FILES } from "@/lib/projects";

export const metadata: Metadata = {
  title: "Unrivaled and the next WNBA contract · Chloe Barroukh",
  description: "Does an Unrivaled spot lead to a bigger WNBA role or salary? A comparison with similar players.",
};

// Numbers are typed in from unrivaled_role/README.md, which the notebook produces.
export default function UnrivaledPayRole() {
  return (
    <article className="max-w-3xl space-y-10 leading-relaxed">
      <ArticleHeader
        eyebrow="Unrivaled · December 2026"
        title="Does an Unrivaled spot lead to a bigger WNBA role, or a bigger paycheck?"
        lede={
          <p>
            After an Unrivaled winter, players&apos; share of the WNBA salary cap grew faster than similar
            players&apos;. Their minutes and starts didn&apos;t, and Unrivaled seems to recruit players whose roles
            are already growing.
          </p>
        }
      />

      <KeyNumbers
        items={[
          { value: "+1.6 pts", label: "more growth in share of the salary cap than similar players" },
          { value: "≈ 0", label: "clear change in minutes or starts once starting roles are matched" },
          { value: "+28 pts", label: "growth in starts the year before 2026 newcomers joined" },
        ]}
      />

      <Section title="The question">
        <p>
          Unrivaled pays WNBA players to play 3-on-3 in the winter, on national TV. A common claim is that it also
          helps their WNBA careers. I compared each Unrivaled player with players who spent the same winter
          overseas, in Athletes Unlimited or resting, and who started from the same WNBA role, production (Game
          Score per 40) and age: 239 player-offseasons from 2024-25 and 2025-26, 89 of them with an Unrivaled spot.
        </p>
      </Section>

      <Section title="What I found">
        <ul className="list-disc space-y-2 pl-5">
          <li>
            <strong>Pay went up.</strong> Unrivaled players&apos; share of the salary cap rose about 1.6
            percentage points more than similar players&apos; (95% range +0.8 to +2.5), by the same amount in 2025
            and in 2026. That is about $112,000 at 2026 pay levels.
          </li>
          <li>
            <strong>Role barely moved.</strong> Minutes share (+0.9 points) and share of games started (+7 points)
            grew a little more, but not clearly more than chance.
          </li>
          <li>
            <strong>Unrivaled picks rising players.</strong> Players who joined in 2026 were already gaining
            minutes and starts fast the year before they joined, but not pay share.
          </li>
        </ul>
        <Figure
          src="/figures/fig1_adjusted_differences.png"
          alt="Dot-and-range chart: pay share +1.6 points after Unrivaled; role differences near zero; large role gains for 2026 newcomers the year before they joined."
          caption="Blue: difference vs similar players after an Unrivaled winter. Gray: the same for 2026 newcomers, a year before they joined."
        />
      </Section>

      <Section title="Checking the salary result">
        <p>
          Salary is measured as a share of each season&apos;s cap, because the 2026 CBA raised the cap from $1.5M
          to $7M. The comparison players lived through the same reset, and the gap is the same in 2025 (old CBA)
          as in 2026. Pay only changes when a player signs a new contract, and 2026 had a huge free-agent class, so
          I also compared free agents with free agents: Unrivaled players weren&apos;t more often free agents (67%
          vs 72% signed new veteran deals), and among new veteran deals the gap was +2.5 points.
        </p>
        <Figure
          src="/figures/fig2_cap_share_before_after.png"
          alt="Scatter of salary cap share before vs after each winter, Unrivaled players in blue and others in gray."
          caption="Each dot is one player in one offseason. Above the line: a bigger share of the cap the next season."
        />
      </Section>

      <Section title="Look up a player">
        <p>
          The <Link href="/players" className="underline">player lookup</Link> shows every Unrivaled player&apos;s
          WNBA season before and after each winter: minutes share, starts, Game Score per 40 and salary.
        </p>
      </Section>

      <Caveat>
        <p>
          These are comparisons, not experiments. Agents, free-agency timing, team cap room and injuries all shape
          pay, and the comparison controls only for starting role, production and age. Values are cap hits, not
          paychecks. Two Unrivaled seasons make for small samples.
        </p>
      </Caveat>

      <SourceLinks
        links={[
          { href: `${REPO_FILES}/unrivaled_role/README.md`, label: "Full write-up" },
          { href: `${REPO_FILES}/unrivaled_role/unrivaled_role_analysis.ipynb`, label: "Notebook" },
          { href: `${REPO_FILES}/docs/decisions.md`, label: "Decision log" },
        ]}
      />
    </article>
  );
}
