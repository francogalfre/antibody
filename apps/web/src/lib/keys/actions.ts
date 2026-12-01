"use server";

import { revalidatePath } from "next/cache";

import { runAuthorizedAction } from "@/lib/forms/guard";
import { INVALID_FORM_MESSAGE } from "@/lib/forms/state";
import { apiKeyDeleteSchema, apiKeyFormSchema } from "@/lib/keys/schema";
import { deleteApiKey, saveApiKey } from "@/lib/keys/store";
import { requireAdministeredOrganization } from "@/lib/organization/authorize";

import type { FormState } from "@/lib/forms/state";

const SETTINGS_PATH = "/settings";
const REPOSITORY_PAGE_PATH = "/repositories/[owner]/[name]";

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
  revalidatePath(REPOSITORY_PAGE_PATH, "page");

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
  revalidatePath(REPOSITORY_PAGE_PATH, "page");

  return state;
}
