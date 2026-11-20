import { Label as LabelPrimitive } from "radix-ui";

import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type LabelProperties = ComponentProps<typeof LabelPrimitive.Root>;

export function Label({ className, ...properties }: LabelProperties) {
  return (
    <LabelPrimitive.Root
      className={mergeClassNames("text-[13px] font-medium text-muted", className)}
      {...properties}
    />
  );
}
