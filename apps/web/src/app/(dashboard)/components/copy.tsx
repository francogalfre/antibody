"use client";

import { useState } from "react";

import { Copy01Icon, Tick02Icon } from "hugeicons-react";

import { Button } from "@antibody/ui/button";

type CopyButtonProperties = {
  text: string;
  label: string;
};

const RESET_DELAY_IN_MILLISECONDS = 2000;

export function CopyButton({ text, label }: CopyButtonProperties) {
  const [isCopied, setIsCopied] = useState(false);

  async function handleCopy(): Promise<void> {
    await navigator.clipboard.writeText(text);

    setIsCopied(true);
    setTimeout(() => setIsCopied(false), RESET_DELAY_IN_MILLISECONDS);
  }

  return (
    <Button type="button" size="small" onClick={handleCopy} aria-live="polite">
      {isCopied ? (
        <Tick02Icon aria-hidden="true" className="size-4" />
      ) : (
        <Copy01Icon aria-hidden="true" className="size-4" />
      )}
      {isCopied ? "Copied" : label}
    </Button>
  );
}
