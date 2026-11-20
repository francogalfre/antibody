"use client";

import { Accordion as AccordionPrimitive } from "radix-ui";

import type { ComponentProps } from "react";

type AccordionItemProperties = ComponentProps<typeof AccordionPrimitive.Item>;

export function AccordionItem(properties: AccordionItemProperties) {
  return <AccordionPrimitive.Item {...properties} />;
}
