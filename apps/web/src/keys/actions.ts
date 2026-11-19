"use server";

import { revalidatePath } from "next/cache";

import { apiKeyDeleteSchema, apiKeyFormSchema } from "@/keys/schema";
import { deleteApiKey, saveApiKey } from "@/keys/store";
import { requireAdministeredOrganization } from "@/organization/authorize";

const SETTINGS_PATH = "/settings";

export async function submitApiKey(form: FormData): Promise<void> {
  const parsed = apiKeyFormSchema.parse({
    owner: form.get("owner"),
    provider: form.get("provider"),
    apiKey: form.get("apiKey"),
  });

  const organization = await requireAdministeredOrganization(parsed.owner);

  await saveApiKey(organization.organizationId, parsed.provider, parsed.apiKey);

  revalidatePath(SETTINGS_PATH);
}

export async function removeApiKey(form: FormData): Promise<void> {
  const parsed = apiKeyDeleteSchema.parse({
    owner: form.get("owner"),
    provider: form.get("provider"),
  });

  const organization = await requireAdministeredOrganization(parsed.owner);

  await deleteApiKey(organization.organizationId, parsed.provider);

  revalidatePath(SETTINGS_PATH);
}
