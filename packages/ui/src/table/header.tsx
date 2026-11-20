import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type TableHeaderProperties = ComponentProps<"thead">;

export function TableHeader({ className, ...properties }: TableHeaderProperties) {
  return <thead className={mergeClassNames("border-b border-line", className)} {...properties} />;
}
