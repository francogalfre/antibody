import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type CardHeaderProperties = ComponentProps<"div">;

export function CardHeader({ className, ...properties }: CardHeaderProperties) {
  return <div className={mergeClassNames("grid gap-1 p-6 pb-0", className)} {...properties} />;
}
