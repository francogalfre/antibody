"use client";

import { AnimatePresence, motion } from "motion/react";
import { Accordion as AccordionPrimitive } from "radix-ui";

import { useAccordionValue } from "@antibody/ui/accordion/context";
import { STATE_TRANSITION } from "@antibody/ui/motion";

import type { ComponentProps } from "react";

type AccordionContentProperties = Omit<
  ComponentProps<typeof AccordionPrimitive.Content>,
  "asChild" | "forceMount"
> & {
  itemValue: string;
};

const COLLAPSED = { height: 0, opacity: 0 } as const;
const EXPANDED = { height: "auto", opacity: 1 } as const;

export function AccordionContent({
  itemValue,
  children,
  className,
  ...properties
}: AccordionContentProperties) {
  const openValue = useAccordionValue();

  return (
    <AnimatePresence initial={false}>
      {openValue === itemValue ? (
        <AccordionPrimitive.Content asChild forceMount {...properties}>
          <motion.div
            className="overflow-hidden"
            initial={COLLAPSED}
            animate={EXPANDED}
            exit={COLLAPSED}
            transition={STATE_TRANSITION}
          >
            <div className={className}>{children}</div>
          </motion.div>
        </AccordionPrimitive.Content>
      ) : null}
    </AnimatePresence>
  );
}
