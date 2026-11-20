"use client";

import { motion } from "motion/react";
import { Tabs as TabsPrimitive } from "radix-ui";

import { HIDDEN_RISEN, SHOWN_RISEN, STATE_TRANSITION } from "@antibody/ui/motion";

import type { ComponentProps } from "react";

type TabsContentProperties = Omit<ComponentProps<typeof TabsPrimitive.Content>, "asChild">;

export function TabsContent({ children, className, ...properties }: TabsContentProperties) {
  return (
    <TabsPrimitive.Content asChild {...properties}>
      <motion.div
        className={className}
        initial={HIDDEN_RISEN}
        animate={SHOWN_RISEN}
        transition={STATE_TRANSITION}
      >
        {children}
      </motion.div>
    </TabsPrimitive.Content>
  );
}
