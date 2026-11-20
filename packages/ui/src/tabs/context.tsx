import { createStrictContext } from "@antibody/ui/context";

export type TabsState = {
  activeValue: string;
  indicatorId: string;
};

export const { Provider: TabsProvider, useStrictContext: useTabsState } =
  createStrictContext<TabsState>("Tabs");
