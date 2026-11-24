import Image from "next/image";

import { SectionHeading } from "@/app/(marketing)/components/heading";
import { Reveal } from "@/app/(marketing)/components/reveal";
import { Steps } from "@/app/(marketing)/components/steps";

const WALL_IMAGE_QUALITY = 100;

export function How() {
  return (
    <section id="how" className="mx-auto max-w-6xl px-6 pb-28 md:px-12 md:pb-40">
      <SectionHeading
        title="Live in three steps."
        subtitle="It runs in your CI, with your model key."
      />
      <Reveal className="relative isolate mt-16 overflow-hidden rounded-3xl border border-line bg-sky">
        <div className="relative aspect-[4/5] w-full sm:aspect-[16/9]">
          <Image
            src="/branding/wall.webp"
            alt="A tiny hooded figure stands at the one lit gap in a colossal dark wall"
            fill
            quality={WALL_IMAGE_QUALITY}
            sizes="(min-width: 1280px) 1152px, 100vw"
            className="object-cover object-center"
          />
        </div>
        <div className="absolute inset-x-4 bottom-4 sm:inset-x-auto sm:top-1/2 sm:bottom-auto sm:left-[5%] sm:w-[min(25rem,42%)] sm:-translate-y-1/2">
          <Steps />
        </div>
      </Reveal>
    </section>
  );
}
