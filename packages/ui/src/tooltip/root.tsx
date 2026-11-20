"use client";

import { Tooltip as TooltipPrimitive } from "radix-ui";
import { useState } from "react";

import { TooltipProvider } from "@antibody/ui/tooltip/context";

import type { ComponentProps } from "react";

type TooltipProperties = ComponentProps<typeof TooltipPrimitive.Root>;

export function Tooltip({
  open,
  defaultOpen = false,
  onOpenChange,
  ...properties
}: TooltipProperties) {
  const [isOpenInternally, setIsOpenInternally] = useState(defaultOpen);

  const isOpen = open ?? isOpenInternally;

  function handleOpenChange(next: boolean): void {
    setIsOpenInternally(next);
    onOpenChange?.(next);
  }

  return (
    <TooltipProvider value={isOpen}>
      <TooltipPrimitive.Provider delayDuration={150}>
        <TooltipPrimitive.Root open={isOpen} onOpenChange={handleOpenChange} {...properties} />
      </TooltipPrimitive.Provider>
    </TooltipProvider>
  );
}
