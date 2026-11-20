import { Label } from "@antibody/ui/label";

import type { ReactNode } from "react";

type FieldProperties = {
  identifier: string;
  label: string;
  children: ReactNode;
};

export function Field({ identifier, label, children }: FieldProperties) {
  return (
    <div className="grid gap-2">
      <Label htmlFor={identifier}>{label}</Label>
      {children}
    </div>
  );
}
