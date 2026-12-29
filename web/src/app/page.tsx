import Link from "next/link";
import { GITHUB, projects } from "@/lib/projects";

export default function Home() {
  return (
    <div className="space-y-12">
      <section className="space-y-4">
        <h1 className="text-3xl font-semibold tracking-tight sm:text-4xl">Women&apos;s basketball, by the numbers</h1>
        <p className="max-w-2xl text-lg text-neutral-600">
          I&apos;m Chloe Barroukh, an MS in Business Analytics student at Loyola Marymount University. These are
          my analyses of the WNBA and Unrivaled, built in Python from public box scores, league stats and salary
          data. Every number traces back to code and notes in{" "}
          <a href={GITHUB} className="underline">
            the GitHub repository
          </a>
          .
        </p>
      </section>

      <section className="space-y-4">
        <h2 className="text-lg font-semibold">Projects</h2>
        <ul className="grid gap-4 sm:grid-cols-2">
          {projects.map((p) => (
            <li key={p.href}>
              <Link
                href={p.href}
                className="flex h-full flex-col rounded-lg border border-neutral-200 p-5 transition hover:border-neutral-400"
              >
                <h3 className="font-semibold">{p.title}</h3>
                <p className="mt-1 text-sm text-neutral-900">{p.question}</p>
                <p className="mt-3 flex-1 text-sm text-neutral-600">{p.takeaway}</p>
                <ul className="mt-4 flex flex-wrap gap-2">
                  {p.tags.map((t) => (
                    <li key={t} className="rounded-full bg-neutral-100 px-2 py-0.5 text-xs text-neutral-600">
                      {t}
                    </li>
                  ))}
                </ul>
              </Link>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
