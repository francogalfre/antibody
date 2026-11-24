import Image from "next/image";

import { PRINCIPLES } from "@/app/(marketing)/lib/principles";

export function Principles() {
  return (
    <section className="relative isolate overflow-hidden border-y border-line">
      <Image src="/branding/field.webp" alt="" fill sizes="100vw" className="-z-10 object-cover" />
      <div className="absolute inset-0 -z-10 bg-void/70" />
      <div className="mx-auto max-w-5xl px-4 py-24 md:px-8">
        <h2 className="max-w-2xl font-display text-4xl leading-tight tracking-[-0.02em] text-bone-bright">
          A problem that came back once should not come back twice.
        </h2>
        <dl className="mt-12 grid gap-10 md:grid-cols-3">
          {PRINCIPLES.map((principle) => (
            <div key={principle.title}>
              <dt className="text-lg font-semibold tracking-tight text-bone-bright">
                {principle.title}
              </dt>
              <dd className="mt-2 text-bone">{principle.description}</dd>
            </div>
          ))}
        </dl>
      </div>
    </section>
  );
}
