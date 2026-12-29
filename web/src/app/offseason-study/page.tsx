import type { Metadata } from "next";
import { ArticleHeader, Caveat, Figure, KeyNumbers, Section, SourceLinks } from "@/components/Article";
import { REPO_FILES } from "@/lib/projects";

export const metadata: Metadata = {
  title: "Does the winter make the summer? · Chloe Barroukh",
  description:
    "Does where a WNBA player spends her offseason (Unrivaled, Athletes Unlimited, overseas or resting) change her next WNBA season?",
};

// Numbers are typed in from docs/decisions.md and notebooks/study1_analysis.ipynb.
export default function OffseasonStudy() {
  return (
    <article className="max-w-3xl space-y-10 leading-relaxed">
      <ArticleHeader
        eyebrow="WNBA offseasons · LMU MS in Business Analytics project · December 2026"
        title="Does the winter make the summer?"
        lede={
          <p>
            Where a WNBA player spends her offseason (Unrivaled, Athletes Unlimited, overseas or resting) made no
            measurable difference to how she played the next WNBA season. With two seasons of data, the study could
            rule out large effects, not small ones.
          </p>
        }
      />

      <KeyNumbers
        items={[
          { value: "+0.4", label: "extra change in Game Score per 40 for Unrivaled players vs resters (p = 0.46)" },
          { value: "1.7", label: "the smallest gap this sample could reliably detect for Unrivaled" },
          { value: "214", label: "player-offseasons, 2024-25 and 2025-26, with 200+ minutes both seasons" },
        ]}
      />

      <Section title="The question">
        <p>
          WNBA players have more winter options than ever. Unrivaled launched in January 2025, Athletes Unlimited
          runs a short season, and overseas leagues still pay many players well. Teams, agents and players all want
          to know whether one of these choices sets a player up for a better summer.
        </p>
        <p>
          I hand-built a list of where every WNBA player spent the 2024-25 and 2025-26 offseasons, with a source for
          each, and compared each player&apos;s WNBA season after the winter with her season before. The main
          measure is Game Score per 40 minutes, a one-number box score summary scaled to a 40-minute game.
        </p>
      </Section>

      <Section title="Method">
        <ul className="list-disc space-y-2 pl-5">
          <li>
            <strong>Difference-in-differences.</strong> Each group&apos;s season-to-season change is compared with the
            change for players who rested, so whatever affected everyone that year cancels out.
          </li>
          <li>
            <strong>Controls</strong> for year, age, changing teams, and playing in more than one league; standard
            errors clustered by player, since many players appear in both offseasons.
          </li>
          <li>
            <strong>Pre-trend check.</strong> Before Unrivaled existed (2019 to 2024), the groups&apos; future members
            moved roughly together, which is what the comparison needs.
          </li>
          <li>
            <strong>Power analysis</strong>, to say how big an effect the data could have found.
          </li>
        </ul>
        <Figure
          src="/figures/study1/fig2_pretrends.png"
          alt="Line chart of mean change in Game Score per 40 by future offseason group, 2019 to 2025; the groups move roughly together before Unrivaled."
          caption="Players grouped by where they spent the 2024-25 offseason. Before Unrivaled, the groups moved roughly together."
        />
      </Section>

      <Section title="What I found">
        <ul className="list-disc space-y-2 pl-5">
          <li>
            <strong>No offseason group stands out.</strong> Compared with resting, Unrivaled players improved by
            +0.4 more, Athletes Unlimited +0.5 and overseas +0.2, and none of these is distinguishable from zero.
          </li>
          <li>
            <strong>&ldquo;No difference found&rdquo; is not &ldquo;no effect&rdquo;.</strong> Gaps smaller than about
            1.7 (Unrivaled), 2.0 (overseas) or 2.6 (Athletes Unlimited) Game Score per 40 points were too small for
            this sample to see.
          </li>
          <li>
            <strong>Individual players swing far more than the groups do.</strong> Single players moved by 5 to 10
            points in either direction, while group averages stayed within a point of each other.
          </li>
        </ul>
        <Figure
          src="/figures/study1/fig3_did.png"
          alt="Dot-and-interval chart: Unrivaled +0.4, Athletes Unlimited +0.5, overseas +0.2 vs rest, all intervals crossing zero; gray boxes show the smallest detectable effect."
          caption="Gray boxes: effects too small to detect with this sample (80% power)."
        />
        <Figure
          src="/figures/study1/fig4_individual_changes.png"
          alt="Strip plot of each player's change in Game Score per 40 by offseason group; wide spread, group averages between +0.1 and +0.8."
          caption="Each dot is one player-offseason; the black line is the group average."
        />
      </Section>

      <Section title="Checks">
        <p>The null result held up in every check I ran:</p>
        <ul className="list-disc space-y-2 pl-5">
          <li>Minimum-minutes cutoffs of 100 and 400 instead of 200.</li>
          <li>
            Dropping resters who were recovering from injury (hand-labeled from news reports): the Unrivaled gap
            shrank from +0.4 to about zero.
          </li>
          <li>Comparing the offseason leagues with each other instead of with rest.</li>
          <li>Looking only at the first 10 games of the next season, where a short-term effect would show.</li>
          <li>Rerunning everything with a WNBA-specific Game Score I designed.</li>
        </ul>
        <p>
          One secondary pattern: 92% of Unrivaled players reached 200 WNBA minutes the next season, against about 75%
          for the other groups. With controls for age and other factors the gap is about 7 points and not
          statistically clear, and it likely reflects who gets invited (established, healthy players) as much as
          anything Unrivaled does.
        </p>
        <Figure
          src="/figures/study1/fig5_availability.png"
          alt="Bar chart: share reaching 200 WNBA minutes the next season, Unrivaled 92%, Athletes Unlimited 74%, overseas 74%, rest 76%."
          caption="Players with 200+ minutes the season before."
        />
      </Section>

      <Caveat>
        <p>
          Two offseasons is a small sample, and the rest group (31 player-offseasons) mixes players who chose to rest
          with players recovering from injury. Overseas minutes are unknown for many stints, and &ldquo;rest&rdquo;
          can include leagues outside the five overseas leagues collected. Players choose their offseasons, so even a
          clear difference wouldn&apos;t prove cause.
        </p>
      </Caveat>

      <SourceLinks
        links={[
          { href: `${REPO_FILES}/notebooks/study1_analysis.ipynb`, label: "Notebook" },
          { href: `${REPO_FILES}/data/study1/study1_analysis_table.csv`, label: "Analysis table" },
          { href: `${REPO_FILES}/docs/decisions.md`, label: "Decision log" },
        ]}
      />
    </article>
  );
}
