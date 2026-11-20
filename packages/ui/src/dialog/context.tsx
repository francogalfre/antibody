import { createStrictContext } from "@antibody/ui/context";

export const { Provider: DialogProvider, useStrictContext: useDialogOpen } =
  createStrictContext<boolean>("Dialog");
