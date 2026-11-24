import { TextAnimate } from "@antibody/ui/textanimate";

import { Reveal } from "@/app/(marketing)/components/reveal";

type HeadingProperties = {
  title: string;
  subtitle?: string;
  className?: string;
};

const SUBTITLE_DELAY_IN_MILLISECONDS = 500;

export function SectionHeading({ title, subtitle, className = "" }: HeadingProperties) {
  return (
    <div className={`min-w-0 max-w-[36rem] ${className}`}>
      <TextAnimate
        as="h2"
        className="font-display text-[clamp(1.875rem,3.6vw,3rem)] leading-[1.06] font-light tracking-[-0.03em] text-bone-bright"
      >
        {title}
      </TextAnimate>
      {subtitle === undefined ? null : (
        <Reveal delayInMilliseconds={SUBTITLE_DELAY_IN_MILLISECONDS}>
          <p className="mt-5 max-w-[28rem] text-[16px] leading-relaxed text-muted">{subtitle}</p>
        </Reveal>
      )}
    </div>
  );
}
