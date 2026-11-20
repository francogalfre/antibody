import { Checkbox } from "@antibody/ui/checkbox";
import { Label } from "@antibody/ui/label";

import type { ComponentProps, ReactNode } from "react";

type OptionProperties = Omit<ComponentProps<typeof Checkbox>, "id" | "children"> & {
  name: string;
  label: string;
  description?: ReactNode;
};

export function Option({ name, value, label, description, ...properties }: OptionProperties) {
  const identifier = `option-${name}-${value ?? "on"}`;

  return (
    <div className="flex items-start gap-3">
      <Checkbox id={identifier} name={name} value={value} className="mt-1" {...properties} />
      <div>
        <Label htmlFor={identifier} className="block cursor-pointer text-[15px] text-bone-bright">
          {label}
        </Label>
        {description ? <span className="block text-[13px] text-muted">{description}</span> : null}
      </div>
    </div>
  );
}
