"use client";

import { Dialog as DialogPrimitive } from "radix-ui";

import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type DialogTitleProperties = ComponentProps<typeof DialogPrimitive.Title>;

export function DialogTitle({ className, ...properties }: DialogTitleProperties) {
  return (
    <DialogPrimitive.Title
      className={mergeClassNames(
        "text-lg font-semibold tracking-tight text-bone-bright",
        className,
      )}
      {...properties}
    />
  );
}
