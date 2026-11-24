import { Player } from "@/app/(marketing)/components/demo/player";
import { SectionHeading } from "@/app/(marketing)/components/heading";
import { Reveal } from "@/app/(marketing)/components/reveal";

export function Demo() {
  return (
    <section id="solution" className="mx-auto max-w-6xl px-6 pb-28 md:px-12 md:pb-40">
      <SectionHeading
        title="One comment becomes one rule."
        subtitle="Antibody reads, groups, fixes and opens the pull request. You review it."
      />
      <Reveal className="mt-16">
        <Player />
      </Reveal>
    </section>
  );
}
