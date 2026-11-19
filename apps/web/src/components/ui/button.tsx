import { Slot } from "@radix-ui/react-slot";
import { cva } from "class-variance-authority";

import { mergeClassNames } from "@/components/ui/classnames";

import type { VariantProps } from "class-variance-authority";
import type { ComponentProps } from "react";

const buttonVariants = cva(
  "inline-flex h-10 items-center justify-center gap-2 rounded-control px-4 text-[15px] font-medium whitespace-nowrap transition-colors duration-150 disabled:pointer-events-none disabled:opacity-50",
  {
    variants: {
      variant: {
        primary: "bg-bone-bright text-void hover:bg-bone",
        secondary:
          "border border-line-strong bg-transparent text-bone hover:border-bone hover:text-bone-bright",
      },
    },
    defaultVariants: { variant: "secondary" },
  },
);

type ButtonProperties = ComponentProps<"button"> &
  VariantProps<typeof buttonVariants> & {
    asChild?: boolean;
  };

export function Button({ className, variant, asChild = false, ...properties }: ButtonProperties) {
  const Component = asChild ? Slot : "button";

  return (
    <Component
      className={mergeClassNames(buttonVariants({ variant }), className)}
      {...properties}
    />
  );
}
