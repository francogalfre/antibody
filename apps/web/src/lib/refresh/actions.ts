"use server";

import { z } from "zod";

import { runAuthorizedAction } from "@/lib/forms/guard";
import { INVALID_FORM_MESSAGE } from "@/lib/forms/state";
import { performWorkflowRefresh } from "@/lib/refresh/perform";

import type { FormState } from "@/lib/forms/state";

const refreshFormSchema = z.object({
  owner: z.string().min(1),
  name: z.string().min(1),
});

export async function submitRefresh(_previous: FormState, form: FormData): Promise<FormState> {
  const parsed = refreshFormSchema.safeParse({ owner: form.get("owner"), name: form.get("name") });

  if (!parsed.success) {
    return { error: INVALID_FORM_MESSAGE };
  }

  return runAuthorizedAction(async () => {
    await performWorkflowRefresh(parsed.data.owner, parsed.data.name);
  });
}
