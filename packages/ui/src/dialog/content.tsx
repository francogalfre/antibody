"use client";

import { AnimatePresence, MotionConfig, motion } from "motion/react";
import { Cancel01Icon } from "hugeicons-react";
import { Dialog as DialogPrimitive } from "radix-ui";

import { mergeClassNames } from "@antibody/ui/classnames";
import { useDialogOpen } from "@antibody/ui/dialog/context";
import {
  FEEDBACK_TRANSITION,
  HIDDEN_RISEN,
  SHOWN_RISEN,
  STATE_TRANSITION,
} from "@antibody/ui/motion";

import type { ComponentProps } from "react";

type DialogContentProperties = Omit<ComponentProps<typeof DialogPrimitive.Content>, "asChild">;

export function DialogContent({ className, children, ...properties }: DialogContentProperties) {
  const isOpen = useDialogOpen();

  return (
    <MotionConfig reducedMotion="user">
      <AnimatePresence>
        {isOpen ? (
          <DialogPrimitive.Portal forceMount>
            <DialogPrimitive.Overlay asChild forceMount>
              <motion.div
                className="fixed inset-0 z-50 bg-void/80 backdrop-blur-[2px]"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                transition={FEEDBACK_TRANSITION}
              />
            </DialogPrimitive.Overlay>
            <DialogPrimitive.Content asChild forceMount {...properties}>
              <motion.div
                className={mergeClassNames(
                  "fixed top-1/2 left-1/2 z-50 grid w-[calc(100%-2rem)] max-w-lg -translate-x-1/2 -translate-y-1/2 gap-4 rounded-panel border border-line-strong bg-surface p-6 text-bone",
                  className,
                )}
                initial={HIDDEN_RISEN}
                animate={SHOWN_RISEN}
                exit={HIDDEN_RISEN}
                transition={STATE_TRANSITION}
              >
                {children}
                <DialogPrimitive.Close
                  aria-label="Close"
                  className="absolute top-4 right-4 inline-flex size-8 cursor-pointer items-center justify-center rounded-control text-muted transition-colors duration-150 hover:bg-line hover:text-bone-bright"
                >
                  <Cancel01Icon className="size-4" aria-hidden="true" />
                </DialogPrimitive.Close>
              </motion.div>
            </DialogPrimitive.Content>
          </DialogPrimitive.Portal>
        ) : null}
      </AnimatePresence>
    </MotionConfig>
  );
}
