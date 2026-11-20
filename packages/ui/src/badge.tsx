import { cva } from "class-variance-authority";

import { mergeClassNames } from "@antibody/ui/classnames";

import type { VariantProps } from "class-variance-authority";
import type { ComponentProps } from "react";

const badgeVariants = cva(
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

type BadgeProperties = ComponentProps<"span"> & VariantProps<typeof badgeVariants>;

export function Badge({ tone, className, ...properties }: BadgeProperties) {
  return <span className={mergeClassNames(badgeVariants({ tone }), className)} {...properties} />;
}
