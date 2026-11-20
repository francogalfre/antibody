"use client";

import { DropdownMenu as DropdownPrimitive } from "radix-ui";

import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type DropdownContentProperties = ComponentProps<typeof DropdownPrimitive.Content>;

export function DropdownContent({
  className,
  sideOffset = 6,
  ...properties
}: DropdownContentProperties) {
  return (
    <DropdownPrimitive.Portal>
      <DropdownPrimitive.Content
        sideOffset={sideOffset}
        className={mergeClassNames(
          "z-50 min-w-40 rounded-control border border-line-strong bg-surface p-1 text-bone",
          className,
        )}
        {...properties}
      />
    </DropdownPrimitive.Portal>
  );
}
