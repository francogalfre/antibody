import { SUCCESS_FORM_STATE } from "@/forms/state";
import { FormFailureError } from "@/forms/failure";

import type { FormState } from "@/forms/state";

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
