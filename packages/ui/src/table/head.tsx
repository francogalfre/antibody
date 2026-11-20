import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type TableHeadProperties = ComponentProps<"th">;

export function TableHead({ className, ...properties }: TableHeadProperties) {
  return (
    <th
      className={mergeClassNames("px-3 py-3 text-[13px] font-medium text-muted", className)}
      {...properties}
    />
  );
}
