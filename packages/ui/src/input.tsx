import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type InputProperties = ComponentProps<"input">;

export function Input({ className, ...properties }: InputProperties) {
  return (
    <input
      className={mergeClassNames(
        "h-10 w-full rounded-control border border-line-strong bg-transparent px-3 text-[15px] text-bone transition-colors duration-150 placeholder:text-muted focus-visible:border-bone",
        className,
      )}
      {...properties}
    />
  );
}
