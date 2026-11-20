import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type TableCellProperties = ComponentProps<"td">;

export function TableCell({ className, ...properties }: TableCellProperties) {
  return <td className={mergeClassNames("px-3 py-4 text-bone", className)} {...properties} />;
}
