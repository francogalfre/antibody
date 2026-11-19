"use client";

import { useActionState } from "react";

import { Button } from "@/components/ui/button";
import { FormMessage } from "@/forms/message";
import { INITIAL_FORM_STATE } from "@/forms/state";
import { removeApiKey } from "@/keys/actions";

import type { ModelProvider } from "@/keys/schema";

type DeleteKeyFormProperties = {
  owner: string;
  provider: ModelProvider;
};

export function DeleteKeyForm({ owner, provider }: DeleteKeyFormProperties) {
  const [state, action] = useActionState(removeApiKey, INITIAL_FORM_STATE);

  return (
    <form action={action}>
      <input type="hidden" name="owner" value={owner} />
      <input type="hidden" name="provider" value={provider} />
      <Button type="submit">Delete</Button>
      <FormMessage state={state} />
    </form>
  );
}
