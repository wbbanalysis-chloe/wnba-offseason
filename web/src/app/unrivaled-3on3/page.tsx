import type { Metadata } from "next";
import { ArticleHeader, Caveat, Figure, KeyNumbers, Section, SourceLinks } from "@/components/Article";
import { REPO_FILES } from "@/lib/projects";

export const metadata: Metadata = {
  title: "Who thrives in 3-on-3? · Chloe Barroukh",
  description: "Which WNBA players do better, or worse, in Unrivaled's 3-on-3 format?",
};

// Numbers are typed in from unrivaled_3on3/README.md, which the notebook produces.
export default function Unrivaled3on3() {
  return (
    <article className="max-w-3xl space-y-10 leading-relaxed">
      <ArticleHeader
        eyebrow="Unrivaled · December 2026"
        title="Which WNBA players thrive in Unrivaled's 3-on-3 format?"
        lede={
          <p>
            Position doesn&apos;t predict who thrives in 3-on-3. WNBA level is a fair guide, and beating it in
            Unrivaled doesn&apos;t carry over from one season to the next.
          </p>
        }
      />

      <KeyNumbers
        items={[
          { value: "+0.2 / −0.3", label: "average rank change for guards / forwards and centers" },
          { value: "0.57", label: "correlation between WNBA and Unrivaled production" },
          { value: "0.01", label: "correlation between a player's 2025 and 2026 rank changes" },
        ]}
      />

      <Section title="The question">
        <p>
          Unrivaled&apos;s court is smaller, there are fewer teammates to share the ball, and the game is faster.
          So a WNBA star isn&apos;t automatically an Unrivaled star. Can you tell from a player&apos;s WNBA season
          who will do better, or worse, in Unrivaled? That&apos;s the question a selection team faces each fall.
        </p>
        <p>
          Unrivaled games score about twice as high as WNBA games, so raw numbers can&apos;t be compared. Instead,
          each player gets a percentile rank among the same group of Unrivaled players, once on her WNBA Game Score
          per 40 and once on her Unrivaled Game Score per 40. Her rank change is the difference: positive means she
          thrived in 3-on-3. 74 player-seasons from 52 players, 2025 and 2026.
        </p>
      </Section>

      <Section title="What I found">
        <ul className="list-disc space-y-2 pl-5">
          <li>
            <strong>Position doesn&apos;t predict it.</strong> Guards and forwards/centers moved by about the same
            amount, and about the same share of each ranked higher in Unrivaled (43% vs 44%).
          </li>
          <li>
            <strong>WNBA level is a fair guide.</strong> Better WNBA players are usually better Unrivaled players,
            with a lot of spread.
          </li>
          <li>
            <strong>Beating your WNBA level doesn&apos;t repeat.</strong> For the 22 players with two qualifying
            seasons, a strong first season said nothing about the second.
          </li>
        </ul>
        <Figure
          src="/figures/fig1_wnba_vs_unrivaled_rank.png"
          alt="Scatter of WNBA rank vs Unrivaled rank: points rise left to right with wide spread; guards and forwards/centers mixed on both sides of the diagonal."
          caption="Each dot is one player in one Unrivaled season. Above the dashed line: ranked higher in Unrivaled than in the WNBA."
        />
        <Figure
          src="/figures/fig2_rank_change_by_position.png"
          alt="Box plots of rank change for guards and forwards/centers, both centered near zero with similar spread."
          caption="The middle half of each group sits in almost the same place."
        />
        <Figure
          src="/figures/fig3_repeat_across_seasons.png"
          alt="Scatter of 2025 vs 2026 rank change for 22 players, with no pattern."
          caption="If thriving in 3-on-3 were a lasting skill, the dots would run from bottom left to top right."
        />
      </Section>

      <Section title="What it means for player selection">
        <p>
          Invite mainly on WNBA production, don&apos;t favor a position, and don&apos;t treat one strong or weak
          Unrivaled season (about 14 games) as proof that someone is or isn&apos;t a 3-on-3 player.
        </p>
      </Section>

      <Caveat>
        <p>
          Two seasons of about 14 games each is a small sample. Ranks are relative to the other Unrivaled players,
          Unrivaled&apos;s stats are rounded per-game averages, and its free throws work differently, so Game Score
          isn&apos;t a perfect match across leagues.
        </p>
      </Caveat>

      <SourceLinks
        links={[
          { href: `${REPO_FILES}/unrivaled_3on3/README.md`, label: "Full write-up" },
          { href: `${REPO_FILES}/unrivaled_3on3/unrivaled_3on3_analysis.ipynb`, label: "Notebook" },
          { href: `${REPO_FILES}/docs/decisions.md`, label: "Decision log" },
        ]}
      />
    </article>
  );
}
