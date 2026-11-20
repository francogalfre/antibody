import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type CardProperties = ComponentProps<"div">;

export function Card({ className, ...properties }: CardProperties) {
  return (
    <div
      className={mergeClassNames(
        "rounded-panel border border-line bg-surface text-bone",
        className,
      )}
      {...properties}
    />
  );
}
