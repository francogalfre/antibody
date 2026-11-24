import { ReviewCard } from "@/app/(marketing)/components/github/thread";
import { SectionHeading } from "@/app/(marketing)/components/heading";
import { Reveal } from "@/app/(marketing)/components/reveal";
import { REVIEW_PULL_REQUEST } from "@/app/(marketing)/lib/thread";

export function Problem() {
  return (
    <section
      id="problem"
      className="mx-auto grid max-w-6xl gap-16 px-6 py-28 md:px-12 md:py-40 lg:grid-cols-[minmax(0,26rem)_minmax(0,1fr)] lg:items-center lg:gap-20"
    >
      <SectionHeading
        title="The same comment, again and again."
        subtitle="Your reviewers repeat it. Your agents repeat the mistake."
      />
      <Reveal className="min-w-0">
        <ReviewCard pullRequest={REVIEW_PULL_REQUEST} />
      </Reveal>
    </section>
  );
}
