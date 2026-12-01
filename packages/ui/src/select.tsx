import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type SelectProperties = ComponentProps<"select">;

export function Select({ className, ...properties }: SelectProperties) {
  return (
    <select
      className={mergeClassNames(
        "h-10 w-full cursor-pointer rounded-control border border-line-strong bg-void px-3 text-[15px] text-bone outline-none transition-[border-color,box-shadow] duration-150 ease-signature hover:border-muted focus-visible:border-bone focus-visible:ring-1 focus-visible:ring-bone/25 disabled:cursor-not-allowed disabled:opacity-50",
        className,
      )}
      {...properties}
    />
  );
}
