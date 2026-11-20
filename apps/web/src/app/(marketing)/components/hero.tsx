import Image from "next/image";

import { CallToAction } from "@/app/(marketing)/components/cta";

type HeroProperties = {
  isSignedIn: boolean;
};

export function Hero({ isSignedIn }: HeroProperties) {
  return (
    <section className="relative isolate overflow-hidden border-b border-line">
      <Image
        src="/branding/monolith.webp"
        alt=""
        fill
        priority
        sizes="100vw"
        className="-z-10 object-cover object-right"
      />
      <div className="absolute inset-0 -z-10 bg-void/55" />
      <div className="mx-auto flex min-h-[640px] max-w-5xl flex-col justify-center gap-6 px-4 py-16 md:px-8">
        <h1 className="max-w-3xl animate-rise font-display text-5xl leading-[1.05] font-normal tracking-[-0.02em] text-bone-bright md:text-7xl">
          Every review comment, only once.
        </h1>
        <p className="max-w-xl text-lg text-bone">
          Antibody keeps your repository ready for AI coding agents. Every few days it reads what
          reviewers and CI keep complaining about and opens a small pull request that improves the
          harness, so the same problem does not come back.
        </p>
        <div>
          <CallToAction isSignedIn={isSignedIn} />
        </div>
        <p className="text-[13px] text-muted">
          Runs in your own CI. Never merges. No source code leaves your repository.
        </p>
      </div>
    </section>
  );
}
