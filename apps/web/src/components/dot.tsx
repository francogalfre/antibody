import { mergeClassNames } from "@/components/ui/classnames";

type DotProperties = {
  isResolved: boolean;
};

export function Dot({ isResolved }: DotProperties) {
  return (
    <span
      aria-hidden="true"
      className={mergeClassNames(
        "inline-block size-1.5 shrink-0 rounded-full transition-colors duration-250 ease-signature",
        isResolved ? "bg-immune" : "bg-infection",
      )}
    />
  );
}
