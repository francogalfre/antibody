import { cva } from "class-variance-authority";
import { Slot } from "radix-ui";

import { mergeClassNames } from "@antibody/ui/classnames";
import { Spinner } from "@antibody/ui/spinner";

import type { VariantProps } from "class-variance-authority";
import type { ComponentProps } from "react";

const buttonVariants = cva(
  "inline-flex cursor-pointer items-center justify-center gap-2 rounded-control font-medium whitespace-nowrap no-underline transition-[color,background-color,border-color,opacity] duration-150 ease-signature disabled:pointer-events-none disabled:opacity-50 aria-busy:pointer-events-none aria-busy:opacity-70 [&_svg]:shrink-0",
  {
    variants: {
      variant: {
        primary:
          "bg-bone-bright text-void hover:bg-bone hover:text-void active:bg-bone active:text-void focus-visible:text-void disabled:bg-bone-bright disabled:text-void",
        secondary:
          "border border-line-strong bg-transparent text-bone hover:border-bone hover:bg-surface hover:text-bone-bright active:bg-surface",
        ghost:
          "bg-transparent text-muted hover:bg-surface hover:text-bone-bright active:bg-surface",
        danger:
          "border border-infection-deep bg-transparent text-infection-text hover:bg-infection-deep hover:text-bone active:bg-infection-deep active:text-bone",
      },
      size: {
        small: "h-8 px-3 text-[13px]",
        medium: "h-10 px-4 text-[15px]",
        icon: "size-9 px-0 text-[15px]",
      },
    },
    defaultVariants: { variant: "secondary", size: "medium" },
  },
);

type ButtonProperties = ComponentProps<"button"> &
  VariantProps<typeof buttonVariants> & {
    asChild?: boolean;
    isLoading?: boolean;
  };

export function Button({
  className,
  variant,
  size,
  asChild = false,
  isLoading = false,
  children,
  disabled,
  ...properties
}: ButtonProperties) {
  const classes = mergeClassNames(buttonVariants({ variant, size }), className);

  if (asChild) {
    return (
      <Slot.Root className={classes} {...properties}>
        {children}
      </Slot.Root>
    );
  }

  return (
    <button
      className={classes}
      disabled={disabled}
      aria-busy={isLoading || undefined}
      {...properties}
    >
      {isLoading ? <Spinner /> : null}
      {children}
    </button>
  );
}
