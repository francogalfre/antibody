"use client";

import { Dialog as DialogPrimitive } from "radix-ui";
import { useState } from "react";

import { DialogProvider } from "@antibody/ui/dialog/context";

import type { ComponentProps } from "react";

type DialogProperties = ComponentProps<typeof DialogPrimitive.Root>;

export function Dialog({
  open,
  defaultOpen = false,
  onOpenChange,
  ...properties
}: DialogProperties) {
  const [isOpenInternally, setIsOpenInternally] = useState(defaultOpen);

  const isOpen = open ?? isOpenInternally;

  function handleOpenChange(next: boolean): void {
    setIsOpenInternally(next);
    onOpenChange?.(next);
  }

  return (
    <DialogProvider value={isOpen}>
      <DialogPrimitive.Root open={isOpen} onOpenChange={handleOpenChange} {...properties} />
    </DialogProvider>
  );
}
