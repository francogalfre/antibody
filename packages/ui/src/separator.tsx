import { Separator as SeparatorPrimitive } from "radix-ui";

import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type SeparatorProperties = ComponentProps<typeof SeparatorPrimitive.Root>;

export function Separator({
  className,
  orientation = "horizontal",
  ...properties
}: SeparatorProperties) {
  return (
    <SeparatorPrimitive.Root
      orientation={orientation}
      className={mergeClassNames(
        "shrink-0 bg-line",
        orientation === "horizontal" ? "h-px w-full" : "h-full w-px",
        className,
      )}
      {...properties}
    />
  );
}
