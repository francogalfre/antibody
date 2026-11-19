import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { removeApiKey, submitApiKey } from "@/keys/actions";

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
              <form action={removeApiKey}>
                <input type="hidden" name="owner" value={owner} />
                <input type="hidden" name="provider" value={stored.provider} />
                <Button type="submit">Delete</Button>
              </form>
            </li>
          ))}
        </ul>
      )}
      <form action={submitApiKey} className="grid max-w-xl gap-4">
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
        <div>
          <Button type="submit">Save key</Button>
        </div>
      </form>
    </section>
  );
}
