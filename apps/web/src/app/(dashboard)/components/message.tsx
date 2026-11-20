import type { FormState } from "@/lib/forms/state";

type FormMessageProperties = {
  state: FormState;
};

export function FormMessage({ state }: FormMessageProperties) {
  if (!state.error) {
    return null;
  }

  return (
    <p role="alert" className="text-[13px] text-infection-text">
      {state.error}
    </p>
  );
}
