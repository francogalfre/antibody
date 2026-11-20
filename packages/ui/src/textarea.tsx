import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type TextareaProperties = ComponentProps<"textarea">;

export function Textarea({ className, ...properties }: TextareaProperties) {
  return (
    <textarea
      className={mergeClassNames(
        "min-h-24 w-full rounded-control border border-line-strong bg-transparent px-3 py-2 text-[15px] text-bone transition-colors duration-150 placeholder:text-muted focus-visible:border-bone",
        className,
      )}
      {...properties}
    />
  );
}
