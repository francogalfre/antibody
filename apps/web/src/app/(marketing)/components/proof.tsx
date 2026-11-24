import { Reveal } from "@/app/(marketing)/components/reveal";
import { METRICS, METRICS_SOURCE } from "@/app/(marketing)/lib/metrics";

export function Proof() {
  return (
    <section id="metrics" className="mx-auto max-w-6xl px-6 pb-28 md:px-12 md:pb-40">
      <Reveal isStaggered className="grid gap-12 md:grid-cols-3">
        {METRICS.map((metric) => (
          <dl key={metric.label} className="flex flex-col-reverse gap-3 border-t border-line pt-6">
            <dt className="text-[15px] text-muted">{metric.label}</dt>
            <dd className="font-display text-[clamp(2.5rem,4.6vw,4rem)] leading-none font-light tracking-[-0.03em] text-bone-bright tabular-nums">
              {metric.figure}
            </dd>
          </dl>
        ))}
      </Reveal>
      <p className="mt-8 text-[13px] text-muted">{METRICS_SOURCE}</p>
    </section>
  );
}
