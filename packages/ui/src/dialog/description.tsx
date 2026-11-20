"use client";

import { Dialog as DialogPrimitive } from "radix-ui";

import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type DialogDescriptionProperties = ComponentProps<typeof DialogPrimitive.Description>;

export function DialogDescription({ className, ...properties }: DialogDescriptionProperties) {
  return (
    <DialogPrimitive.Description
      className={mergeClassNames("text-[13px] text-muted", className)}
      {...properties}
    />
  );
}
