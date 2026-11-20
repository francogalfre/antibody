import { createStrictContext } from "@antibody/ui/context";

export const { Provider: TooltipProvider, useStrictContext: useTooltipOpen } =
  createStrictContext<boolean>("Tooltip");
