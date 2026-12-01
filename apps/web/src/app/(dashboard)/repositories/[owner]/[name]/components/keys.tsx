import { Badge } from "@antibody/ui/badge";

import { DeleteKeyForm } from "@/app/(dashboard)/settings/components/delete";
import { SaveKeyForm } from "@/app/(dashboard)/settings/components/insert";
import { humanizeIdentifier } from "@/utils/format";

import type { StoredKeySummary } from "@/lib/keys/schema";

type RepositoryKeysProperties = {
  owner: string;
  name: string;
  storedKeys: StoredKeySummary[];
};

function describeKeyInUse(storedKeys: StoredKeySummary[], owner: string): string {
  if (storedKeys.some((key) => key.scope === "repository")) {
    return "This repository uses its own key.";
  }

  if (storedKeys.length > 0) {
    return `This repository uses the key shared by ${owner}. Save a key below to give it its own.`;
  }

  return "No key saved. The agent job reads the ANTIBODY_MODEL_KEY secret instead.";
}

export function RepositoryKeys({ owner, name, storedKeys }: RepositoryKeysProperties) {
  return (
    <div className="mt-4 grid gap-6">
      <p className="text-[14px] text-bone">{describeKeyInUse(storedKeys, owner)}</p>
      {storedKeys.length > 0 ? (
        <ul className="divide-y divide-line border-y border-line">
          {storedKeys.map((stored) => (
            <li
              key={`${stored.scope}-${stored.provider}`}
              className="flex flex-wrap items-center justify-between gap-3 py-4"
            >
              <span className="capitalize">{humanizeIdentifier(stored.provider)}</span>
              <Badge tone={stored.scope === "repository" ? "immune" : "neutral"}>
                {stored.scope === "repository" ? "This repository" : `Shared by ${owner}`}
              </Badge>
              <span className="font-mono text-[14px] text-muted">
                <span aria-hidden="true">•••• </span>
                <span className="sr-only">ending in </span>
                {stored.lastFour}
              </span>
              {stored.scope === "repository" ? (
                <DeleteKeyForm owner={owner} repositoryName={name} provider={stored.provider} />
              ) : (
                <span className="text-[13px] text-muted">Change it in Settings</span>
              )}
            </li>
          ))}
        </ul>
      ) : null}
      <SaveKeyForm owner={owner} repositoryName={name} submitLabel="Save key for this repository" />
    </div>
  );
}
