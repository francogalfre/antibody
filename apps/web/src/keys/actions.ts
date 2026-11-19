"use server";

import { revalidatePath } from "next/cache";

import { runAuthorizedAction } from "@/forms/guard";
import { INVALID_FORM_MESSAGE } from "@/forms/state";
import { apiKeyDeleteSchema, apiKeyFormSchema } from "@/keys/schema";
import { deleteApiKey, saveApiKey } from "@/keys/store";
import { requireAdministeredOrganization } from "@/organization/authorize";

import type { FormState } from "@/forms/state";

const SETTINGS_PATH = "/settings";

export async function submitApiKey(_previous: FormState, form: FormData): Promise<FormState> {
  const parsed = apiKeyFormSchema.safeParse({
    owner: form.get("owner"),
    provider: form.get("provider"),
    apiKey: form.get("apiKey"),
  });

  if (!parsed.success) {
    return { error: INVALID_FORM_MESSAGE };
  }

  const state = await runAuthorizedAction(async () => {
    const organization = await requireAdministeredOrganization(parsed.data.owner);

    await saveApiKey(organization.organizationId, parsed.data.provider, parsed.data.apiKey);
  });

  revalidatePath(SETTINGS_PATH);

  return state;
}

export async function removeApiKey(_previous: FormState, form: FormData): Promise<FormState> {
  const parsed = apiKeyDeleteSchema.safeParse({
    owner: form.get("owner"),
    provider: form.get("provider"),
  });

  if (!parsed.success) {
    return { error: INVALID_FORM_MESSAGE };
  }

  const state = await runAuthorizedAction(async () => {
    const organization = await requireAdministeredOrganization(parsed.data.owner);

    await deleteApiKey(organization.organizationId, parsed.data.provider);
  });

  revalidatePath(SETTINGS_PATH);

  return state;
}
