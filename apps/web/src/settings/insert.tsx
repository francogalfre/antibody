"use client";

import { useActionState } from "react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { FormMessage } from "@/forms/message";
import { INITIAL_FORM_STATE } from "@/forms/state";
import { submitApiKey } from "@/keys/actions";

type SaveKeyFormProperties = {
  owner: string;
};

export function SaveKeyForm({ owner }: SaveKeyFormProperties) {
  const [state, action] = useActionState(submitApiKey, INITIAL_FORM_STATE);

  return (
    <form action={action} className="grid max-w-xl gap-4">
      <input type="hidden" name="owner" value={owner} />
      <label className="grid gap-2">
        <span className="text-[13px] font-medium text-muted">Provider</span>
        <Select name="provider" defaultValue="openrouter">
          <option value="openrouter">OpenRouter</option>
          <option value="vercel_ai_gateway">Vercel AI Gateway</option>
        </Select>
      </label>
      <label className="grid gap-2">
        <span className="text-[13px] font-medium text-muted">API key</span>
        <Input name="apiKey" type="password" autoComplete="off" required />
      </label>
      <p className="text-[13px] text-muted">
        Create the key with a spending limit. Antibody encrypts it and shows only its last four
        characters.
      </p>
      <FormMessage state={state} />
      <div>
        <Button type="submit">Save key</Button>
      </div>
    </form>
  );
}
