"use server";

import { revalidatePath } from "next/cache";

import { activationRequestSchema } from "@/lib/activation/schema";
import { updateRepositoryActivation } from "@/lib/activation/store";
import { requireSession } from "@/lib/auth/session";
import { runAuthorizedAction } from "@/lib/forms/guard";
import { INVALID_FORM_MESSAGE } from "@/lib/forms/state";
import { requireRepositoryAccess } from "@/lib/organization/lookup";

import type { ActivationRequest } from "@/lib/activation/schema";
import type { FormState } from "@/lib/forms/state";

const REPOSITORIES_PATH = "/repositories";

export async function setRepositoryActivation(request: ActivationRequest): Promise<FormState> {
  const parsed = activationRequestSchema.safeParse(request);

  if (!parsed.success) {
    return { error: INVALID_FORM_MESSAGE };
  }

  await requireSession();

  const { owner, name, isActive } = parsed.data;

  const state = await runAuthorizedAction(async () => {
    const { organization, repository } = await requireRepositoryAccess(owner, name);

    await updateRepositoryActivation(
      organization.organizationId,
      repository.owner,
      repository.name,
      isActive,
    );
  });

  revalidatePath(REPOSITORIES_PATH, "layout");

  return state;
}
