"use client";

import { Checkbox as CheckboxPrimitive } from "radix-ui";

import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type CheckboxProperties = ComponentProps<typeof CheckboxPrimitive.Root>;

export function Checkbox({ className, ...properties }: CheckboxProperties) {
  return (
    <CheckboxPrimitive.Root
      className={mergeClassNames(
        "flex size-4 shrink-0 cursor-pointer items-center justify-center rounded-[4px] border border-line-strong bg-transparent transition-colors duration-150 data-[state=checked]:border-bone-bright data-[state=checked]:bg-bone-bright disabled:cursor-not-allowed disabled:opacity-50",
        className,
      )}
      {...properties}
    >
      <CheckboxPrimitive.Indicator className="size-2 rounded-[1px] bg-void" />
    </CheckboxPrimitive.Root>
  );
}
