"use client";

import { useActionState } from "react";

import { Button } from "@antibody/ui/button";

import { FormMessage } from "@/app/(dashboard)/components/message";
import { INITIAL_FORM_STATE } from "@/lib/forms/state";
import { submitRefresh } from "@/lib/refresh/actions";

type RefreshFormProperties = {
  owner: string;
  name: string;
};

export function RefreshForm({ owner, name }: RefreshFormProperties) {
  const [state, action, isPending] = useActionState(submitRefresh, INITIAL_FORM_STATE);

  return (
    <form
      action={action}
      className="mt-6 flex flex-wrap items-center justify-between gap-4 rounded-panel border border-line px-4 py-3"
    >
      <input type="hidden" name="owner" value={owner} />
      <input type="hidden" name="name" value={name} />
      <p className="text-[14px] text-bone">
        The workflow in this repository is from an older version. Update it so the schedule and the
        Active switch take effect.
      </p>
      <Button type="submit" variant="primary" isLoading={isPending}>
        Update workflow
      </Button>
      <FormMessage state={state} />
    </form>
  );
}
