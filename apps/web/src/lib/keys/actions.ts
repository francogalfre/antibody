"use server";

import { revalidatePath } from "next/cache";

import { FormFailureError } from "@/lib/forms/failure";
import { runAuthorizedAction } from "@/lib/forms/guard";
import { INVALID_FORM_MESSAGE } from "@/lib/forms/state";
import { apiKeyDeleteSchema, apiKeyFormSchema } from "@/lib/keys/schema";
import { deleteApiKey, findRepositoryId, saveApiKey } from "@/lib/keys/store";
import { requireAdministeredOrganization } from "@/lib/organization/authorize";
import { requireRepositoryAccess } from "@/lib/organization/lookup";

import type { FormState } from "@/lib/forms/state";
import type { ModelProvider } from "@/lib/keys/schema";
import type { KeyTarget } from "@/lib/keys/store";

const SETTINGS_PATH = "/settings";
const REPOSITORY_PAGE_PATH = "/repositories/[owner]/[name]";
const MISSING_REPOSITORY_MESSAGE =
  "This repository is not synced yet. Open the projects page first.";

type KeyScopeRequest = {
  owner: string;
  name: string | null;
  provider: ModelProvider;
};

async function resolveKeyTarget(request: KeyScopeRequest): Promise<KeyTarget> {
  const organization = await requireAdministeredOrganization(request.owner);

  if (request.name === null) {
    return {
      organizationId: organization.organizationId,
      provider: request.provider,
      repositoryId: null,
    };
  }

  const { repository } = await requireRepositoryAccess(request.owner, request.name);
  const repositoryId = await findRepositoryId(
    organization.organizationId,
    repository.owner,
    repository.name,
  );

  if (!repositoryId) {
    throw new FormFailureError(MISSING_REPOSITORY_MESSAGE);
  }

  return { organizationId: organization.organizationId, provider: request.provider, repositoryId };
}

function refreshKeyPages(): void {
  revalidatePath(SETTINGS_PATH);
  revalidatePath(REPOSITORY_PAGE_PATH, "page");
}

export async function submitApiKey(_previous: FormState, form: FormData): Promise<FormState> {
  const parsed = apiKeyFormSchema.safeParse({
    owner: form.get("owner"),
    name: form.get("name"),
    provider: form.get("provider"),
    apiKey: form.get("apiKey"),
  });

  if (!parsed.success) {
    return { error: INVALID_FORM_MESSAGE };
  }

  const state = await runAuthorizedAction(async () => {
    const target = await resolveKeyTarget(parsed.data);

    await saveApiKey(target, parsed.data.apiKey);
  });

  refreshKeyPages();

  return state;
}

export async function removeApiKey(_previous: FormState, form: FormData): Promise<FormState> {
  const parsed = apiKeyDeleteSchema.safeParse({
    owner: form.get("owner"),
    name: form.get("name"),
    provider: form.get("provider"),
  });

  if (!parsed.success) {
    return { error: INVALID_FORM_MESSAGE };
  }

  const state = await runAuthorizedAction(async () => {
    await deleteApiKey(await resolveKeyTarget(parsed.data));
  });

  refreshKeyPages();

  return state;
}
