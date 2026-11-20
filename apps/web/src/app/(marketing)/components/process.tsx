import Image from "next/image";

import { STEPS } from "@/app/(marketing)/lib/steps";

export function Process() {
  return (
    <section className="mx-auto max-w-5xl px-4 py-16 md:px-8">
      <h2 className="text-xl font-semibold tracking-tight text-bone-bright">How it works</h2>
      <div className="relative mt-8 h-48 overflow-hidden rounded-panel border border-line">
        <Image
          src="/branding/fork.webp"
          alt=""
          fill
          sizes="(min-width: 1024px) 960px, 100vw"
          className="object-cover"
        />
      </div>
      <ol className="mt-12 grid gap-12 md:grid-cols-2">
        {STEPS.map((step, index) => (
          <li key={step.title} className="flex gap-4">
            <span className="font-mono text-3xl text-muted">{index + 1}</span>
            <div>
              <h3 className="text-lg font-semibold tracking-tight text-bone-bright">
                {step.title}
              </h3>
              <p className="mt-2 text-bone">{step.description}</p>
            </div>
          </li>
        ))}
      </ol>
    </section>
  );
}
