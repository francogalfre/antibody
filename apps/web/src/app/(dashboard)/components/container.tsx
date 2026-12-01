import { mergeClassNames } from "@antibody/ui/classnames";

import type { ReactNode } from "react";

type PageContainerProperties = {
  size?: "wide" | "narrow";
  children: ReactNode;
  className?: string;
};

export function PageContainer({ size = "wide", children, className }: PageContainerProperties) {
  return (
    <main
      className={mergeClassNames(
        "mx-auto w-full px-4 py-10 md:px-8 md:py-12",
        size === "wide" ? "max-w-6xl" : "max-w-3xl",
        className,
      )}
    >
      {children}
    </main>
  );
}
