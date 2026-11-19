import { mergeClassNames } from "@/components/ui/classnames";

import type { ComponentProps, ReactNode } from "react";

type CheckboxProperties = Omit<ComponentProps<"input">, "type" | "children"> & {
  label: string;
  description?: ReactNode;
};

export function Checkbox({ label, description, className, ...properties }: CheckboxProperties) {
  return (
    <label className="flex cursor-pointer items-start gap-3">
      <input
        type="checkbox"
        className={mergeClassNames("mt-1 size-4 accent-bone-bright", className)}
        {...properties}
      />
      <span>
        <span className="block text-bone-bright">{label}</span>
        {description ? <span className="block text-[13px] text-muted">{description}</span> : null}
      </span>
    </label>
  );
}
