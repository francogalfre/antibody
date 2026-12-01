import type { ReactNode } from "react";

type RunSectionProperties = {
  title: string;
  children: ReactNode;
};

export function RunSection({ title, children }: RunSectionProperties) {
  return (
    <section className="grid gap-2 text-[15px]">
      <h3 className="text-[13px] font-medium text-muted">{title}</h3>
      {children}
    </section>
  );
}
