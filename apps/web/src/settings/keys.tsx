import { DeleteKeyForm } from "@/settings/delete";
import { SaveKeyForm } from "@/settings/insert";

import type { StoredKeySummary } from "@/keys/schema";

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
              <span>{stored.provider.replaceAll("_", " ")}</span>
              <span className="font-mono text-[14px] text-muted">ending in {stored.lastFour}</span>
              <DeleteKeyForm owner={owner} provider={stored.provider} />
            </li>
          ))}
        </ul>
      )}
      <SaveKeyForm owner={owner} />
    </section>
  );
}
