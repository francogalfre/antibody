import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type TableBodyProperties = ComponentProps<"tbody">;

export function TableBody({ className, ...properties }: TableBodyProperties) {
  return <tbody className={mergeClassNames("divide-y divide-line", className)} {...properties} />;
}
