import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type InputProperties = ComponentProps<"input">;

export function Input({ className, ...properties }: InputProperties) {
  return (
    <input
      className={mergeClassNames(
        "h-10 w-full rounded-control border border-line-strong bg-transparent px-3 text-[15px] text-bone outline-none transition-[border-color,box-shadow] duration-150 ease-signature placeholder:text-muted hover:border-muted focus-visible:border-bone focus-visible:ring-1 focus-visible:ring-bone/25 disabled:cursor-not-allowed disabled:opacity-50 aria-invalid:border-infection",
        className,
      )}
      {...properties}
    />
  );
}
