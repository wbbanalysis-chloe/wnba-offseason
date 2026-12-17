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
];

export const GITHUB = "https://github.com/wbbanalysis-chloe/wnba-offseason";
export const REPO_FILES = `${GITHUB}/blob/main`;
