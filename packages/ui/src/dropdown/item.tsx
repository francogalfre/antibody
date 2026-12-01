"use client";

import { DropdownMenu as DropdownPrimitive } from "radix-ui";

import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type DropdownItemProperties = ComponentProps<typeof DropdownPrimitive.Item>;

export function DropdownItem({ className, ...properties }: DropdownItemProperties) {
  return (
    <DropdownPrimitive.Item
      className={mergeClassNames(
        "flex cursor-pointer items-center gap-2.5 rounded-control px-2.5 py-2 text-[14px] text-bone no-underline outline-none transition-colors duration-150 data-[disabled]:pointer-events-none data-[disabled]:opacity-50 data-[highlighted]:bg-line data-[highlighted]:text-bone-bright [&_svg]:size-4 [&_svg]:shrink-0 [&_svg]:text-muted",
        className,
      )}
      {...properties}
    />
  );
}
