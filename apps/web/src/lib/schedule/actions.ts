"use server";

import { revalidatePath } from "next/cache";

import { runAuthorizedAction } from "@/lib/forms/guard";
import { INVALID_FORM_MESSAGE } from "@/lib/forms/state";
import { requireAdministeredOrganization } from "@/lib/organization/authorize";
import { requireRepositoryAccess } from "@/lib/organization/lookup";
import { scheduleFormSchema } from "@/lib/schedule/schema";
import { saveRepositorySchedule } from "@/lib/schedule/store";

import type { FormState } from "@/lib/forms/state";

const REPOSITORY_PAGE_PATH = "/repositories/[owner]/[name]";

export async function submitSchedule(_previous: FormState, form: FormData): Promise<FormState> {
  const parsed = scheduleFormSchema.safeParse({
    owner: form.get("owner"),
    name: form.get("name"),
    kind: form.get("kind"),
    weekday: form.get("weekday"),
  });

  if (!parsed.success) {
    return { error: INVALID_FORM_MESSAGE };
  }

  const { owner, name, kind, weekday } = parsed.data;

  const state = await runAuthorizedAction(async () => {
    const { repository } = await requireRepositoryAccess(owner, name);
    const organization = await requireAdministeredOrganization(repository.owner);

    await saveRepositorySchedule(organization.organizationId, repository.owner, repository.name, {
      kind,
      weekday,
    });
  });

  revalidatePath(REPOSITORY_PAGE_PATH, "page");

  return state;
}
