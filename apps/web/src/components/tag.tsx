import { cva } from "class-variance-authority";

import type { VariantProps } from "class-variance-authority";
import type { ReactNode } from "react";

const tagVariants = cva(
  "inline-flex items-center rounded-full px-3 py-0.5 text-[13px] font-medium whitespace-nowrap",
  {
    variants: {
      tone: {
        infection: "bg-infection-deep text-bone",
        immune: "border border-immune text-immune-text",
        neutral: "border border-line-strong text-muted",
      },
    },
    defaultVariants: { tone: "neutral" },
  },
);

type TagProperties = VariantProps<typeof tagVariants> & {
  children: ReactNode;
};

export function Tag({ tone, children }: TagProperties) {
  return <span className={tagVariants({ tone })}>{children}</span>;
}
