import Image from "next/image";

import { TextAnimate } from "@antibody/ui/textanimate";

import { CallToAction } from "@/app/(marketing)/components/cta";
import { Reveal } from "@/app/(marketing)/components/reveal";

type HeroProperties = {
  isSignedIn: boolean;
};

const HERO_IMAGE_QUALITY = 100;
const TITLE_DELAY_IN_SECONDS = 0.3;
const DESCRIPTION_DELAY_IN_MILLISECONDS = 1500;
const ACTION_DELAY_IN_MILLISECONDS = 1900;

export function Hero({ isSignedIn }: HeroProperties) {
  return (
    <section className="relative isolate flex h-svh min-h-[640px] w-full overflow-hidden bg-infection-sky">
      <div className="absolute inset-x-0 bottom-0 -z-10 h-[64%] md:inset-0 md:h-full">
        <Image
          src="/branding/portal.webp"
          alt="A hooded figure walks toward an ancient stone arch across a red desert"
          fill
          preload
          quality={HERO_IMAGE_QUALITY}
          sizes="100vw"
          className="object-cover object-[78%_center] md:object-[70%_center]"
        />
      </div>
      <div className="mx-auto flex h-full w-full max-w-7xl flex-col px-6 pt-28 md:justify-center md:px-12 md:pt-0 lg:px-20">
        <TextAnimate
          as="h1"
          delayInSeconds={TITLE_DELAY_IN_SECONDS}
          className="max-w-[46rem] font-display text-[clamp(2.25rem,4.4vw,4rem)] leading-[1.04] font-normal tracking-[-0.045em] text-bone-bright"
        >
          Your codebase should learn from every review.
        </TextAnimate>
        <Reveal delayInMilliseconds={DESCRIPTION_DELAY_IN_MILLISECONDS} className="mt-4">
          <p className="max-w-[26rem] text-[16px] text-pretty leading-relaxed text-bone-bright/75 [mask-image:linear-gradient(to_bottom,black_30%,rgba(0,0,0,0.35))]">
            Antibody reads the review comments that keep coming back and opens a pull request that
            fixes the cause.
          </p>
        </Reveal>
        <Reveal delayInMilliseconds={ACTION_DELAY_IN_MILLISECONDS} className="mt-12">
          <CallToAction isSignedIn={isSignedIn} />
        </Reveal>
      </div>
    </section>
  );
}
