"use client";

import { DropdownMenu as DropdownPrimitive } from "radix-ui";

import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type DropdownContentProperties = ComponentProps<typeof DropdownPrimitive.Content>;

export function DropdownContent({
  className,
  sideOffset = 8,
  align = "end",
  ...properties
}: DropdownContentProperties) {
  return (
    <DropdownPrimitive.Portal>
      <DropdownPrimitive.Content
        sideOffset={sideOffset}
        align={align}
        className={mergeClassNames(
          "z-50 min-w-52 origin-(--radix-dropdown-menu-content-transform-origin) rounded-panel border border-line-strong bg-surface p-1.5 text-bone data-[state=closed]:animate-menu-out data-[state=open]:animate-menu-in",
          className,
        )}
        {...properties}
      />
    </DropdownPrimitive.Portal>
  );
}
