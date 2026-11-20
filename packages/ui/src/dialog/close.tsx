"use client";

import { Dialog as DialogPrimitive } from "radix-ui";

import type { ComponentProps } from "react";

type DialogCloseProperties = ComponentProps<typeof DialogPrimitive.Close>;

export function DialogClose(properties: DialogCloseProperties) {
  return <DialogPrimitive.Close {...properties} />;
}
