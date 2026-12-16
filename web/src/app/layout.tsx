import type { Metadata } from "next";
import Link from "next/link";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";

const geistSans = Geist({ variable: "--font-geist-sans", subsets: ["latin"] });
const geistMono = Geist_Mono({ variable: "--font-geist-mono", subsets: ["latin"] });

export const metadata: Metadata = {
  title: "Unrivaled to WNBA",
  description:
    "Look up any Unrivaled player and see her WNBA role and salary before and after each Unrivaled winter.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}>
      <body className="flex min-h-full flex-col font-sans">
        <header className="border-b border-neutral-200">
          <nav className="mx-auto flex max-w-4xl items-center justify-between px-5 py-4">
            <Link href="/" className="font-semibold tracking-tight">
              Unrivaled → WNBA
            </Link>
            <div className="flex gap-5 text-sm text-neutral-600">
              <Link href="/" className="hover:text-neutral-900">
                Players
              </Link>
              <Link href="/findings" className="hover:text-neutral-900">
                Findings
              </Link>
            </div>
          </nav>
        </header>
        <main className="mx-auto w-full max-w-4xl flex-1 px-5 py-8">{children}</main>
        <footer className="border-t border-neutral-200 text-xs text-neutral-500">
          <div className="mx-auto max-w-4xl px-5 py-5 leading-relaxed">
            Data: Unrivaled stats pages, ESPN box scores via sportsdataverse, and the Her Hoop Stats WNBA
            Salary Cap Database. A change from one season to the next has many causes (age, injuries,
            teammates, contracts); this site shows what happened, not why. Built by Chloe Barroukh ·{" "}
            <a className="underline" href="https://github.com/wbbanalysis-chloe/wnba-offseason">
              code and analysis on GitHub
            </a>
          </div>
        </footer>
      </body>
    </html>
  );
}
