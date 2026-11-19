"use server";

import { runAuthorizedAction } from "@/forms/guard";
import { INVALID_FORM_MESSAGE } from "@/forms/state";
import { parseSetupForm } from "@/setup/parse";
import { performSetup } from "@/setup/perform";

import type { FormState } from "@/forms/state";

export async function submitSetup(_previous: FormState, form: FormData): Promise<FormState> {
  const parsed = parseSetupForm(form);

  if (!parsed.success) {
    return { error: INVALID_FORM_MESSAGE };
  }

  return runAuthorizedAction(async () => {
    await performSetup(parsed.data);
  });
}
