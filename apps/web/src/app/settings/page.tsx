import { Empty } from "@/components/empty";
import { listStoredKeys } from "@/keys/store";
import { loadWorkspace } from "@/organization/workspace";
import { Keys } from "@/settings/keys";

import type { OrganizationAccess } from "@/organization/schema";

export const metadata = { title: "Settings" };

async function renderOrganization(access: OrganizationAccess) {
  const owner = access.installation.accountLogin;
  const storedKeys = await listStoredKeys(access.organizationId);

  return (
    <section key={access.organizationId} className="mt-12">
      <h2 className="text-lg font-semibold tracking-tight text-bone-bright">
        Model keys for {owner}
      </h2>
      <Keys owner={owner} storedKeys={storedKeys} />
    </section>
  );
}

export default async function SettingsPage() {
  const workspace = await loadWorkspace();

  const sections = await Promise.all(workspace.organizations.map(renderOrganization));

  return (
    <main className="mx-auto max-w-5xl px-4 py-12 md:px-8">
      <h1 className="text-3xl font-semibold tracking-tight text-bone-bright">Settings</h1>
      {sections.length === 0 ? (
        <Empty message="Install the GitHub App to save a model key." />
      ) : (
        sections
      )}
    </main>
  );
}
