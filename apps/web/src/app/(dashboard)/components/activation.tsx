"use client";

import { useOptimistic, useState, useTransition } from "react";

import { Switch } from "@antibody/ui/switch";

import { setRepositoryActivation } from "@/lib/activation/actions";

type ActivationToggleProperties = {
  owner: string;
  name: string;
  isActive: boolean;
};

export function ActivationToggle({ owner, name, isActive }: ActivationToggleProperties) {
  const [optimisticActive, setOptimisticActive] = useOptimistic(isActive);
  const [error, setError] = useState<string | null>(null);
  const [isPending, startTransition] = useTransition();

  function handleChange(next: boolean): void {
    setError(null);

    startTransition(async () => {
      setOptimisticActive(next);

      const state = await setRepositoryActivation({ owner, name, isActive: next });

      setError(state.error);
    });
  }

  return (
    <div className="flex flex-col items-end gap-1">
      <div className="flex items-center gap-2">
        <span className="text-[13px] text-muted">{optimisticActive ? "Active" : "Inactive"}</span>
        <Switch
          checked={optimisticActive}
          disabled={isPending}
          onCheckedChange={handleChange}
          aria-label={`Antibody on ${owner}/${name}`}
        />
      </div>
      {error ? (
        <p role="alert" className="text-[13px] text-infection-text">
          {error}
        </p>
      ) : null}
    </div>
  );
}
