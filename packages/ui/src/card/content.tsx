import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type CardContentProperties = ComponentProps<"div">;

export function CardContent({ className, ...properties }: CardContentProperties) {
  return <div className={mergeClassNames("p-6", className)} {...properties} />;
}
