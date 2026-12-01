import { Loading03Icon } from "hugeicons-react";

import { mergeClassNames } from "@antibody/ui/classnames";

type SpinnerProperties = {
  className?: string;
};

export function Spinner({ className }: SpinnerProperties) {
  return (
    <Loading03Icon
      aria-hidden="true"
      className={mergeClassNames("size-4 animate-spin", className)}
    />
  );
}
