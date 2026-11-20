import { Logo } from "@/components/layout/logo";

import type { ReactNode } from "react";

type HeaderProperties = {
  children?: ReactNode;
};

export function Header({ children }: HeaderProperties) {
  return (
    <header className="mx-auto flex w-full max-w-5xl items-center justify-between px-4 py-4 md:px-8">
      <Logo />
      {children}
    </header>
  );
}
