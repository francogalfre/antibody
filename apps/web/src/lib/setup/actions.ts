"use server";

import { runAuthorizedAction } from "@/lib/forms/guard";
import { INVALID_FORM_MESSAGE } from "@/lib/forms/state";
import { parseSetupForm } from "@/lib/setup/parse";
import { performSetup } from "@/lib/setup/perform";

import type { FormState } from "@/lib/forms/state";

export async function submitSetup(_previous: FormState, form: FormData): Promise<FormState> {
  const parsed = parseSetupForm(form);

  if (!parsed.success) {
    return { error: INVALID_FORM_MESSAGE };
  }

  return runAuthorizedAction(async () => {
    await performSetup(parsed.data);
  });
}
