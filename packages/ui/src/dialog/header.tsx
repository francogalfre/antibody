import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type DialogHeaderProperties = ComponentProps<"div">;

export function DialogHeader({ className, ...properties }: DialogHeaderProperties) {
  return <div className={mergeClassNames("grid gap-1", className)} {...properties} />;
}
