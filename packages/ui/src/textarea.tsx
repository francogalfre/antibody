import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type TextareaProperties = ComponentProps<"textarea">;

export function Textarea({ className, ...properties }: TextareaProperties) {
  return (
    <textarea
      className={mergeClassNames(
        "min-h-24 w-full rounded-control border border-line-strong bg-transparent px-3 py-2 text-[15px] text-bone outline-none transition-[border-color,box-shadow] duration-150 ease-signature placeholder:text-muted hover:border-muted focus-visible:border-bone focus-visible:ring-1 focus-visible:ring-bone/25 disabled:cursor-not-allowed disabled:opacity-50",
        className,
      )}
      {...properties}
    />
  );
}
