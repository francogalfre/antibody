import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type SkeletonProperties = ComponentProps<"div">;

export function Skeleton({ className, ...properties }: SkeletonProperties) {
  return (
    <div
      className={mergeClassNames("animate-shimmer rounded-control bg-line", className)}
      {...properties}
    />
  );
}
