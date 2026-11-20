import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type TableRowProperties = ComponentProps<"tr">;

export function TableRow({ className, ...properties }: TableRowProperties) {
  return (
    <tr className={mergeClassNames("transition-colors duration-150", className)} {...properties} />
  );
}
