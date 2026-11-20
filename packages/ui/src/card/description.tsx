import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type CardDescriptionProperties = ComponentProps<"p">;

export function CardDescription({ className, ...properties }: CardDescriptionProperties) {
  return <p className={mergeClassNames("text-[13px] text-muted", className)} {...properties} />;
}
