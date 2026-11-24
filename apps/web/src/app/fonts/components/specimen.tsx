import Image from "next/image";

import type { Pairing } from "@/app/fonts/lib/pairings";

type SpecimenProperties = {
  pairing: Pairing;
  index: number;
};

const IMAGE_QUALITY = 90;

export function Specimen({ pairing, index }: SpecimenProperties) {
  return (
    <article id={pairing.id} className="grid gap-5">
      <header className="flex flex-wrap items-baseline justify-between gap-3 text-[14px]">
        <p className="text-bone-bright">
          <span className="mr-3 font-mono text-muted">{index + 1}</span>
          {pairing.display.name} + {pairing.text.name} + {pairing.mono.name}
        </p>
        <p className="max-w-xl text-muted">{pairing.note}</p>
      </header>
      <div className="relative aspect-[16/9] w-full overflow-hidden rounded-panel border border-line">
        <Image
          src="/branding/footer.webp"
          alt=""
          fill
          quality={IMAGE_QUALITY}
          sizes="(min-width: 1280px) 1200px, 100vw"
          className="object-cover object-bottom"
        />
        <div
          className="absolute top-[26%] left-[6%] flex w-[52%] flex-col items-start gap-6"
          style={{ fontFamily: pairing.text.family }}
        >
          <h2
            className="text-[clamp(1.5rem,3.6vw,3.25rem)] leading-[1.04] text-bone-bright"
            style={{
              fontFamily: pairing.display.family,
              fontWeight: pairing.displayWeight,
              letterSpacing: pairing.displayTracking,
            }}
          >
            Never repeat a review comment.
          </h2>
          <div className="hidden max-w-[22rem] flex-col items-start gap-5 md:flex">
            <p className="text-[clamp(0.875rem,1.2vw,1.0625rem)] leading-relaxed text-bone/85">
              Antibody turns the comments your team keeps repeating into pull requests that fix the
              repository itself.
            </p>
            <span className="rounded-control bg-bone-bright px-4 py-2 text-[14px] font-medium text-void">
              Add Antibody
            </span>
          </div>
        </div>
      </div>
      <div
        className="grid gap-6 border-t border-line pt-5 md:grid-cols-2"
        style={{ fontFamily: pairing.text.family }}
      >
        <p className="max-w-[60ch] text-[15px] leading-relaxed text-bone">
          The same comment appeared in 5 pull requests in 3 weeks. Antibody opened one pull request
          with a lint rule and a line in your agent instructions. The next 12 pull requests had no
          comment about it.
        </p>
        <p
          className="text-[13px] leading-relaxed text-muted"
          style={{ fontFamily: pairing.mono.family }}
        >
          .claude/rules/logging.md +3 lines
          <br />
          oxlint.json no-console error
          <br />
          Cost USD 0.04. 2,140 comments stopped.
        </p>
      </div>
    </article>
  );
}
