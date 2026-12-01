"use client";

import { useActionState } from "react";

import { Button } from "@antibody/ui/button";
import { Input } from "@antibody/ui/input";
import { Select } from "@antibody/ui/select";

import { Field } from "@/app/(dashboard)/components/field";
import { FormMessage } from "@/app/(dashboard)/components/message";
import { INITIAL_FORM_STATE } from "@/lib/forms/state";
import { submitApiKey } from "@/lib/keys/actions";

type SaveKeyFormProperties = {
  owner: string;
  repositoryName?: string;
  submitLabel?: string;
};

export function SaveKeyForm({
  owner,
  repositoryName,
  submitLabel = "Save key",
}: SaveKeyFormProperties) {
  const [state, action, isPending] = useActionState(submitApiKey, INITIAL_FORM_STATE);

  return (
    <form action={action} className="grid gap-4">
      <input type="hidden" name="owner" value={owner} />
      {repositoryName ? <input type="hidden" name="name" value={repositoryName} /> : null}
      <Field identifier="provider" label="Provider">
        <Select
          id="provider"
          name="provider"
          defaultValue="openrouter"
          options={[
            { value: "openrouter", label: "OpenRouter" },
            { value: "vercel_ai_gateway", label: "Vercel AI Gateway" },
          ]}
        />
      </Field>
      <Field identifier="apiKey" label="API key">
        <Input id="apiKey" name="apiKey" type="password" autoComplete="off" required />
      </Field>
      <p className="text-[13px] text-muted">
        Create the key with a spending limit. Antibody encrypts it and shows only its last four
        characters.
      </p>
      <FormMessage state={state} />
      <div>
        <Button type="submit" isLoading={isPending}>
          {submitLabel}
        </Button>
      </div>
    </form>
  );
}
