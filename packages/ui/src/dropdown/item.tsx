"use client";

import { DropdownMenu as DropdownPrimitive } from "radix-ui";

import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type DropdownItemProperties = ComponentProps<typeof DropdownPrimitive.Item>;

export function DropdownItem({ className, ...properties }: DropdownItemProperties) {
  return (
    <DropdownPrimitive.Item
      className={mergeClassNames(
        "flex cursor-pointer items-center rounded-[6px] px-3 py-2 text-[15px] transition-colors duration-150 data-[highlighted]:bg-line data-[highlighted]:text-bone-bright",
        className,
      )}
      {...properties}
    />
  );
}
