import type { Metadata } from "next";
import Image from "next/image";

export const metadata: Metadata = { title: "Findings · Unrivaled to WNBA" };

const REPO = "https://github.com/wbbanalysis-chloe/wnba-offseason/blob/main";

function Figure({ src, alt, caption }: { src: string; alt: string; caption: string }) {
  return (
    <figure className="space-y-2">
      <Image src={src} alt={alt} width={1100} height={800} className="h-auto w-full rounded border border-neutral-200" />
      <figcaption className="text-xs text-neutral-500">{caption}</figcaption>
    </figure>
  );
}

export default function Findings() {
  return (
    <article className="max-w-3xl space-y-10 leading-relaxed">
      <header>
        <h1 className="text-3xl font-semibold tracking-tight">Findings</h1>
        <p className="mt-3 text-neutral-600">
          Two questions about Unrivaled&apos;s first two seasons (2025 and 2026), answered with WNBA box scores,
          Unrivaled&apos;s stats and WNBA salary data. Every number and choice is documented in the{" "}
          <a href="https://github.com/wbbanalysis-chloe/wnba-offseason" className="underline">
            GitHub repository
          </a>
          .
        </p>
      </header>

      <section className="space-y-4">
        <h2 className="text-xl font-semibold">1. Does an Unrivaled spot lead to a bigger WNBA role or paycheck?</h2>
        <p>
          Each Unrivaled player is compared with players who spent the same winter overseas, in Athletes Unlimited
          or resting, and who started from the same WNBA role, production (Game Score per 40) and age. 239
          player-offseasons, 89 of them Unrivaled.
        </p>
        <ul className="list-disc space-y-2 pl-5">
          <li>
            <strong>Pay went up.</strong> Unrivaled players&apos; share of the salary cap rose about 1.6
            percentage points more than similar players&apos; (95% range +0.8 to +2.5), by the same amount in
            2025 and in 2026. Salary is measured as a share of each year&apos;s cap because the 2026 CBA raised
            the cap from $1.5M to $7M.
          </li>
          <li>
            <strong>Role barely moved.</strong> Minutes share (+0.9 points) and share of games started (+7
            points) grew a little more, but not clearly more than chance.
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
        <p className="text-sm">
          <a href={`${REPO}/unrivaled_role/README.md`} className="underline">
            Full method, limitations and notebook →
          </a>
        </p>
      </section>

      <section className="space-y-4">
        <h2 className="text-xl font-semibold">2. Which WNBA players thrive in the 3-on-3 format?</h2>
        <p>
          Each player&apos;s rank among Unrivaled players on Game Score per 40, compared with her rank on her WNBA
          season just before (74 player-seasons).
        </p>
        <ul className="list-disc space-y-2 pl-5">
          <li>
            <strong>Position doesn&apos;t predict it.</strong> Guards and forwards/centers moved by about the same
            amount (+0.2 and −0.3 percentile points on average).
          </li>
          <li>
            <strong>WNBA level is a fair guide</strong> (correlation 0.57 between WNBA and Unrivaled production).
          </li>
          <li>
            <strong>Beating your WNBA level doesn&apos;t repeat.</strong> For players with two seasons, the
            correlation between their 2025 and 2026 rank changes is 0.01.
          </li>
        </ul>
        <Figure
          src="/figures/fig1_wnba_vs_unrivaled_rank.png"
          alt="Scatter of WNBA rank vs Unrivaled rank: points rise left to right with wide spread; guards and forwards/centers mixed on both sides of the diagonal."
          caption="Each dot is one player in one Unrivaled season."
        />
        <p className="text-sm">
          <a href={`${REPO}/unrivaled_3on3/README.md`} className="underline">
            Full method, limitations and notebook →
          </a>
        </p>
      </section>

      <section className="space-y-2 rounded-lg bg-neutral-50 p-4 text-sm text-neutral-700">
        <h2 className="font-semibold text-neutral-900">What this doesn&apos;t show</h2>
        <p>
          These are comparisons, not experiments. Contracts, free-agency timing, injuries, teammates and age all
          shape a player&apos;s next season, and two Unrivaled seasons make for small samples.
        </p>
      </section>
    </article>
  );
}
