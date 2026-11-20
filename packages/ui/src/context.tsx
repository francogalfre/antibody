import { createContext, useContext } from "react";

import type { ReactNode } from "react";

type ProviderProperties<Value> = {
  value: Value;
  children: ReactNode;
};

type StrictContext<Value> = {
  Provider: (properties: ProviderProperties<Value>) => ReactNode;
  useStrictContext: () => Value;
};

export function createStrictContext<Value>(name: string): StrictContext<Value> {
  const Context = createContext<Value | null>(null);

  function Provider({ value, children }: ProviderProperties<Value>): ReactNode {
    return <Context.Provider value={value}>{children}</Context.Provider>;
  }

  function useStrictContext(): Value {
    const value = useContext(Context);

    if (value === null) {
      throw new Error(`${name} must be used inside its provider`);
    }

    return value;
  }

  return { Provider, useStrictContext };
}
