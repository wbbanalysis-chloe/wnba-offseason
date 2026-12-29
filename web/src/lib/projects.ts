// The analyses shown on the home page, in display order. Each one gets its own page.
// Add an entry here when its page is added.
export type Project = {
  href: string;
  title: string;
  question: string;
  takeaway: string;
  tags: string[];
};

export const projects: Project[] = [
  {
    href: "/unrivaled-pay-role",
    title: "Unrivaled and the next WNBA contract",
    question: "Does an Unrivaled spot lead to a bigger WNBA role, or a bigger paycheck?",
    takeaway:
      "Pay share rose about 1.6 points of the salary cap more than for similar players; roles barely moved. Includes a lookup for every Unrivaled player.",
    tags: ["Regression", "Salary data", "Next.js lookup"],
  },
  {
    href: "/unrivaled-3on3",
    title: "Who thrives in 3-on-3?",
    question: "Can you tell from a player's WNBA season who will do better in Unrivaled's format?",
    takeaway:
      "Position doesn't predict it, WNBA level is a fair guide, and beating your WNBA level doesn't repeat from one season to the next.",
    tags: ["Percentile ranks", "pandas", "matplotlib"],
  },
  {
    href: "/offseason-study",
    title: "Does the winter make the summer?",
    question:
      "Does where a WNBA player spends her offseason (Unrivaled, Athletes Unlimited, overseas or resting) change her next season?",
    takeaway:
      "No offseason made a measurable difference. With two seasons of data, the study could rule out large effects, not small ones.",
    tags: ["Difference-in-differences", "Power analysis", "Hand-built dataset"],
  },
  {
    href: "/wnba-game-score",
    title: "A Game Score built for the WNBA",
    question: "Hollinger's Game Score was tuned by hand for the NBA. What happens if you fit it to WNBA data?",
    takeaway:
      "Refit weights track team point margin better on seasons the fit never saw (0.885 vs 0.835) and stop rewarding volume shooting.",
    tags: ["Regression", "Out-of-sample testing", "Metric design"],
  },
  {
    href: "/breakout-2027",
    title: "Who breaks out in 2027?",
    question: "Can box scores alone tell you which WNBA players are about to make a big jump?",
    takeaway:
      "Tested on 2019-2026, the rankings find breakouts about three times as often as chance. Jordan Harrison, Mackenzie Holmes and Aneesah Morrow make both 2027 top 10s.",
    tags: ["Logistic regression", "Rolling backtest", "Forecasting"],
  },
];

export const GITHUB = "https://github.com/wbbanalysis-chloe/wnba-offseason";
export const REPO_FILES = `${GITHUB}/blob/main`;
