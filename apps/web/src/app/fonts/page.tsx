import { Specimen } from "@/app/fonts/components/specimen";
import { PAIRINGS } from "@/app/fonts/lib/pairings";

import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Fonts",
  robots: { index: false },
};

export default function FontsPage() {
  return (
    <main className="mx-auto grid max-w-6xl gap-24 px-6 py-20 md:px-12">
      <header className="grid gap-3">
        <h1 className="font-display text-[clamp(1.75rem,2.6vw,2.5rem)] tracking-[-0.025em] text-bone-bright">
          Type pairings
        </h1>
        <p className="max-w-xl text-[15px] text-muted">
          Six pairings of display, text and mono, each over the same hero. All are free on Google
          Fonts.
        </p>
      </header>
      {PAIRINGS.map((pairing, index) => (
        <Specimen key={pairing.id} pairing={pairing} index={index} />
      ))}
    </main>
  );
}
