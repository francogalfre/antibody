import Image from "next/image";

import { CallToAction } from "@/app/(marketing)/components/cta";

type ClosingProperties = {
  isSignedIn: boolean;
};

const WATCHER_SIZE_IN_PIXELS = 160;

export function Closing({ isSignedIn }: ClosingProperties) {
  return (
    <section className="mx-auto flex max-w-5xl flex-wrap items-center gap-8 px-4 pb-24 md:px-8">
      <Image
        src="/branding/watcher.webp"
        alt=""
        width={WATCHER_SIZE_IN_PIXELS}
        height={WATCHER_SIZE_IN_PIXELS}
        className="rounded-panel border border-line"
      />
      <div className="grid gap-4">
        <h2 className="font-display text-3xl tracking-[-0.02em] text-bone-bright">
          Build immunity.
        </h2>
        <p className="max-w-md text-bone">
          The free diagnosis shows your harness score and the five problems reviewers repeated most
          in 90 days.
        </p>
        <div>
          <CallToAction isSignedIn={isSignedIn} />
        </div>
      </div>
    </section>
  );
}
