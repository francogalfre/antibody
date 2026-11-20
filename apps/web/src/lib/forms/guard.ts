import { SUCCESS_FORM_STATE } from "@/lib/forms/state";
import { FormFailureError } from "@/lib/forms/failure";

import type { FormState } from "@/lib/forms/state";

export async function runAuthorizedAction(action: () => Promise<void>): Promise<FormState> {
  try {
    await action();
  } catch (error) {
    if (error instanceof FormFailureError) {
      return { error: error.message };
    }

    throw error;
  }

  return SUCCESS_FORM_STATE;
}
