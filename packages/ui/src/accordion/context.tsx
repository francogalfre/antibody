import { createStrictContext } from "@antibody/ui/context";

export const { Provider: AccordionProvider, useStrictContext: useAccordionValue } =
  createStrictContext<string>("Accordion");
