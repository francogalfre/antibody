"use client";

import { Accordion as AccordionPrimitive } from "radix-ui";

import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type AccordionTriggerProperties = ComponentProps<typeof AccordionPrimitive.Trigger>;

export function AccordionTrigger({
  className,
  children,
  ...properties
}: AccordionTriggerProperties) {
  return (
    <AccordionPrimitive.Header className="flex">
      <AccordionPrimitive.Trigger
        className={mergeClassNames(
          "group flex flex-1 cursor-pointer items-center justify-between gap-4 py-4 text-left text-bone-bright motion-colors hover:text-bone",
          className,
        )}
        {...properties}
      >
        {children}
        <svg
          aria-hidden="true"
          viewBox="0 0 16 16"
          className="size-4 shrink-0 text-muted motion-transform group-data-[state=open]:rotate-45"
        >
          <path d="M8 2v12M2 8h12" stroke="currentColor" strokeWidth="1.5" fill="none" />
        </svg>
      </AccordionPrimitive.Trigger>
    </AccordionPrimitive.Header>
  );
}
