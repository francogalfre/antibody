import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type DialogFooterProperties = ComponentProps<"div">;

export function DialogFooter({ className, ...properties }: DialogFooterProperties) {
  return <div className={mergeClassNames("flex justify-end gap-3", className)} {...properties} />;
}
