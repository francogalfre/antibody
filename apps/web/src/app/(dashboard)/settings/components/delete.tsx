"use client";

import { useActionState } from "react";

import { Button } from "@antibody/ui/button";
import { FormMessage } from "@/app/(dashboard)/components/message";
import { INITIAL_FORM_STATE } from "@/lib/forms/state";
import { removeApiKey } from "@/lib/keys/actions";

import type { ModelProvider } from "@/lib/keys/schema";

type DeleteKeyFormProperties = {
  owner: string;
  repositoryName?: string;
  provider: ModelProvider;
};

export function DeleteKeyForm({ owner, repositoryName, provider }: DeleteKeyFormProperties) {
  const [state, action, isPending] = useActionState(removeApiKey, INITIAL_FORM_STATE);

  return (
    <form action={action}>
      <input type="hidden" name="owner" value={owner} />
      {repositoryName ? <input type="hidden" name="name" value={repositoryName} /> : null}
      <input type="hidden" name="provider" value={provider} />
      <Button type="submit" variant="danger" size="small" isLoading={isPending}>
        Delete
      </Button>
      <FormMessage state={state} />
    </form>
  );
}
