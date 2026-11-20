import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type TableProperties = ComponentProps<"table">;

export function Table({ className, ...properties }: TableProperties) {
  return (
    <table
      className={mergeClassNames("w-full border-collapse text-left text-[15px]", className)}
      {...properties}
    />
  );
}
