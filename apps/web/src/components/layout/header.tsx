import { mergeClassNames } from "@antibody/ui/classnames";

import { Logo } from "@/components/layout/logo";

import type { ReactNode } from "react";

type HeaderProperties = {
  children?: ReactNode;
  className?: string;
};

export function Header({ children, className }: HeaderProperties) {
  return (
    <header
      className={mergeClassNames(
        "mx-auto flex w-full max-w-5xl items-center justify-between px-4 py-4 md:px-8",
        className,
      )}
    >
      <Logo />
      {children}
    </header>
  );
}
