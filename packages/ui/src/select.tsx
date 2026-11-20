import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type SelectProperties = ComponentProps<"select">;

export function Select({ className, ...properties }: SelectProperties) {
  return (
    <select
      className={mergeClassNames(
        "h-10 w-full rounded-control border border-line-strong bg-void px-3 text-[15px] text-bone transition-colors duration-150 focus-visible:border-bone",
        className,
      )}
      {...properties}
    />
  );
}
