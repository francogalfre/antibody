import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type CardTitleProperties = ComponentProps<"h3">;

export function CardTitle({ className, ...properties }: CardTitleProperties) {
  return (
    <h3
      className={mergeClassNames(
        "text-lg font-semibold tracking-tight text-bone-bright",
        className,
      )}
      {...properties}
    />
  );
}
