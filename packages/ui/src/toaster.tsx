"use client";

import { Toaster as SonnerToaster } from "sonner";

import type { ComponentProps } from "react";

type ToasterProperties = ComponentProps<typeof SonnerToaster>;

const TOAST_CLASS_NAMES = {
  toast: "!rounded-panel !border !border-line-strong !bg-surface !text-bone",
  description: "!text-muted",
} as const;

export function Toaster(properties: ToasterProperties) {
  return (
    <SonnerToaster theme="dark" toastOptions={{ classNames: TOAST_CLASS_NAMES }} {...properties} />
  );
}
