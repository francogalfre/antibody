"use client";

import { Dialog as DialogPrimitive } from "radix-ui";

import type { ComponentProps } from "react";

type DialogTriggerProperties = ComponentProps<typeof DialogPrimitive.Trigger>;

export function DialogTrigger(properties: DialogTriggerProperties) {
  return <DialogPrimitive.Trigger {...properties} />;
}
