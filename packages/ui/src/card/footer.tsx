import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type CardFooterProperties = ComponentProps<"div">;

export function CardFooter({ className, ...properties }: CardFooterProperties) {
  return (
    <div
      className={mergeClassNames("flex items-center gap-3 p-6 pt-0", className)}
      {...properties}
    />
  );
}
