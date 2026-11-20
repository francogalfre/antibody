import { Separator } from "@antibody/ui/separator";

import { Logo } from "@/components/layout/logo";

export function Footer() {
  return (
    <footer className="mx-auto max-w-5xl px-4 pb-12 md:px-8">
      <Separator />
      <div className="mt-8 flex flex-wrap items-center justify-between gap-4">
        <Logo />
        <p className="text-[13px] text-muted">Every review comment, only once.</p>
      </div>
    </footer>
  );
}
