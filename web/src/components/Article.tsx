// Building blocks shared by every analysis page, so they all read the same way:
// header (question + one-line answer), key numbers, sections, figures, and links.
import Image from "next/image";
import type { ReactNode } from "react";

export function ArticleHeader({ eyebrow, title, lede }: { eyebrow: string; title: string; lede: ReactNode }) {
  return (
    <header className="space-y-3">
      <p className="text-xs font-medium uppercase tracking-wide text-neutral-500">{eyebrow}</p>
      <h1 className="text-3xl font-semibold tracking-tight sm:text-4xl">{title}</h1>
      <div className="max-w-2xl text-lg text-neutral-600">{lede}</div>
    </header>
  );
}

export function KeyNumbers({ items }: { items: { value: string; label: string }[] }) {
  return (
    <dl className="grid gap-4 sm:grid-cols-3">
      {items.map((h) => (
        <div key={h.label} className="rounded-lg border border-neutral-200 p-4">
          <dt className="text-2xl font-semibold tabular-nums">{h.value}</dt>
          <dd className="mt-1 text-sm text-neutral-600">{h.label}</dd>
        </div>
      ))}
    </dl>
  );
}

export function Section({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="space-y-4">
      <h2 className="text-xl font-semibold">{title}</h2>
      {children}
    </section>
  );
}

export function Figure({ src, alt, caption }: { src: string; alt: string; caption: string }) {
  return (
    <figure className="space-y-2">
      <Image
        src={src}
        alt={alt}
        width={1100}
        height={800}
        className="h-auto w-full rounded border border-neutral-200"
      />
      <figcaption className="text-xs text-neutral-500">{caption}</figcaption>
    </figure>
  );
}

export function Caveat({ children }: { children: ReactNode }) {
  return (
    <aside className="space-y-2 rounded-lg bg-neutral-50 p-4 text-sm text-neutral-700">
      <h2 className="font-semibold text-neutral-900">What this doesn&apos;t show</h2>
      {children}
    </aside>
  );
}

export function SourceLinks({ links }: { links: { href: string; label: string }[] }) {
  return (
    <ul className="flex flex-wrap gap-x-5 gap-y-2 border-t border-neutral-200 pt-4 text-sm">
      {links.map((l) => (
        <li key={l.href}>
          <a href={l.href} className="underline">
            {l.label} →
          </a>
        </li>
      ))}
    </ul>
  );
}
