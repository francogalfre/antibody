"use server";

import { redirect } from "next/navigation";

import { requireSession } from "@/lib/auth/session";
import { feedbackFormSchema } from "@/lib/feedback/schema";
import { insertFeedbackForRun } from "@/lib/feedback/store";
import { runAuthorizedAction } from "@/lib/forms/guard";
import { INVALID_FORM_MESSAGE } from "@/lib/forms/state";
import { requireRepositoryAccess } from "@/lib/organization/lookup";

import type { FormState } from "@/lib/forms/state";

const FEEDBACK_PATH = "/feedback";

export async function submitFeedback(_previous: FormState, form: FormData): Promise<FormState> {
  const parsed = feedbackFormSchema.safeParse({
    owner: form.get("owner"),
    name: form.get("name"),
    runId: form.get("runId"),
    message: form.get("message"),
  });

  if (!parsed.success) {
    return { error: INVALID_FORM_MESSAGE };
  }

  const { owner, name, runId, message } = parsed.data;

  const state = await runAuthorizedAction(async () => {
    const session = await requireSession();
    const { organization } = await requireRepositoryAccess(owner, name);

    await insertFeedbackForRun(organization.organizationId, owner, name, {
      runId,
      userId: session.user.id,
      message,
    });
  });

  if (state.error) {
    return state;
  }

  redirect(`${FEEDBACK_PATH}?repository=${encodeURIComponent(`${owner}/${name}`)}&saved=1`);
}
