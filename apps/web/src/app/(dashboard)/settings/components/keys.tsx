import { DeleteKeyForm } from "@/app/(dashboard)/settings/components/delete";
import { SaveKeyForm } from "@/app/(dashboard)/settings/components/insert";

import { humanizeIdentifier } from "@/utils/format";

import type { StoredKeySummary } from "@/lib/keys/schema";

type KeysProperties = {
  owner: string;
  storedKeys: StoredKeySummary[];
};

export function Keys({ owner, storedKeys }: KeysProperties) {
  return (
    <section className="mt-4 grid gap-6">
      {storedKeys.length === 0 ? (
        <p className="text-muted">
          No model key saved. The agent job reads the ANTIBODY_MODEL_KEY secret instead.
        </p>
      ) : (
        <ul className="divide-y divide-line border-y border-line">
          {storedKeys.map((stored) => (
            <li key={stored.provider} className="flex items-center justify-between gap-4 py-4">
              <span>{humanizeIdentifier(stored.provider)}</span>
              <span className="font-mono text-[14px] text-muted">
                <span aria-hidden="true">•••• </span>
                <span className="sr-only">ending in </span>
                {stored.lastFour}
              </span>
              <DeleteKeyForm owner={owner} provider={stored.provider} />
            </li>
          ))}
        </ul>
      )}
      <SaveKeyForm owner={owner} />
    </section>
  );
}
