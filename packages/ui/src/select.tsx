"use client";

import { ArrowDown01Icon, Tick02Icon } from "hugeicons-react";
import { Select as SelectPrimitive } from "radix-ui";

import { mergeClassNames } from "@antibody/ui/classnames";

export type SelectOption = {
  value: string;
  label: string;
};

type SelectProperties = {
  options: SelectOption[];
  value?: string;
  defaultValue?: string;
  onValueChange?: (value: string) => void;
  name?: string;
  id?: string;
  placeholder?: string;
  disabled?: boolean;
  required?: boolean;
  className?: string;
  "aria-label"?: string;
};

export function Select({
  options,
  placeholder,
  className,
  id,
  "aria-label": ariaLabel,
  ...properties
}: SelectProperties) {
  return (
    <SelectPrimitive.Root {...properties}>
      <SelectPrimitive.Trigger
        id={id}
        aria-label={ariaLabel}
        className={mergeClassNames(
          "group flex h-10 w-full cursor-pointer items-center justify-between gap-3 rounded-control border border-line-strong bg-void py-0 pr-3 pl-3 text-left text-[15px] text-bone outline-none motion-field hover:border-muted focus-visible:border-bone focus-visible:ring-1 focus-visible:ring-bone/25 disabled:cursor-not-allowed disabled:opacity-50 data-[state=open]:border-bone data-[placeholder]:text-muted",
          className,
        )}
      >
        <span className="truncate">
          <SelectPrimitive.Value placeholder={placeholder} />
        </span>
        <SelectPrimitive.Icon asChild>
          <ArrowDown01Icon
            aria-hidden="true"
            className="size-4 shrink-0 text-muted motion-transform group-data-[state=open]:rotate-180"
          />
        </SelectPrimitive.Icon>
      </SelectPrimitive.Trigger>
      <SelectPrimitive.Portal>
        <SelectPrimitive.Content
          position="popper"
          sideOffset={8}
          className="z-50 max-h-72 min-w-(--radix-select-trigger-width) origin-(--radix-select-content-transform-origin) overflow-hidden rounded-panel border border-line-strong bg-surface p-1.5 text-bone data-[state=closed]:animate-menu-out data-[state=open]:animate-menu-in"
        >
          <SelectPrimitive.Viewport>
            {options.map((option) => (
              <SelectPrimitive.Item
                key={option.value}
                value={option.value}
                className="relative flex cursor-pointer items-center rounded-control py-2 pr-8 pl-2.5 text-[14px] outline-none motion-colors select-none data-[disabled]:pointer-events-none data-[disabled]:opacity-50 data-[highlighted]:bg-line data-[highlighted]:text-bone-bright"
              >
                <SelectPrimitive.ItemText>{option.label}</SelectPrimitive.ItemText>
                <SelectPrimitive.ItemIndicator className="absolute right-2.5 inline-flex">
                  <Tick02Icon aria-hidden="true" className="size-4 text-bone-bright" />
                </SelectPrimitive.ItemIndicator>
              </SelectPrimitive.Item>
            ))}
          </SelectPrimitive.Viewport>
        </SelectPrimitive.Content>
      </SelectPrimitive.Portal>
    </SelectPrimitive.Root>
  );
}
