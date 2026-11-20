"use client";

import { MotionConfig } from "motion/react";
import { Accordion as AccordionPrimitive } from "radix-ui";
import { useState } from "react";

import { AccordionProvider } from "@antibody/ui/accordion/context";
import { mergeClassNames } from "@antibody/ui/classnames";

import type { ComponentProps } from "react";

type AccordionProperties = Omit<
  ComponentProps<typeof AccordionPrimitive.Root>,
  "type" | "value" | "defaultValue" | "onValueChange" | "collapsible"
> & {
  value?: string;
  defaultValue?: string;
  onValueChange?: (value: string) => void;
};

export function Accordion({
  value,
  defaultValue = "",
  onValueChange,
  className,
  ...properties
}: AccordionProperties) {
  const [openValueInternally, setOpenValueInternally] = useState(defaultValue);

  const openValue = value ?? openValueInternally;

  function handleValueChange(next: string): void {
    setOpenValueInternally(next);
    onValueChange?.(next);
  }

  return (
    <MotionConfig reducedMotion="user">
      <AccordionProvider value={openValue}>
        <AccordionPrimitive.Root
          type="single"
          collapsible
          value={openValue}
          onValueChange={handleValueChange}
          className={mergeClassNames("divide-y divide-line border-y border-line", className)}
          {...properties}
        />
      </AccordionProvider>
    </MotionConfig>
  );
}
