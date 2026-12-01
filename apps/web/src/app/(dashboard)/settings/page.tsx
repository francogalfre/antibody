import { Empty } from "@antibody/ui/empty";
import { PageContainer } from "@/app/(dashboard)/components/container";
import { listStoredKeys } from "@/lib/keys/store";
import { loadWorkspace } from "@/lib/organization/workspace";
import { Keys } from "@/app/(dashboard)/settings/components/keys";

import type { Metadata } from "next";

import type { OrganizationAccess } from "@/lib/organization/schema";

export const metadata: Metadata = {
  title: "Settings",
  description: "Model keys for each GitHub account Antibody is installed on.",
};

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
    <PageContainer size="narrow">
      <h1 className="text-3xl font-semibold tracking-tight text-bone-bright">Settings</h1>
      {sections.length === 0 ? (
        <Empty message="Install the GitHub App to save a model key." />
      ) : (
        sections
      )}
    </PageContainer>
  );
}
