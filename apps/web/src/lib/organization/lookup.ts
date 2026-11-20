import { notFound } from "next/navigation";

import { findAccessibleRepository } from "@/lib/github/access";
import { loadWorkspace } from "@/lib/organization/workspace";

import type { AccessibleRepository } from "@/lib/github/schema";
import type { OrganizationAccess } from "@/lib/organization/schema";

export type RepositoryAccess = {
  organization: OrganizationAccess;
  repository: AccessibleRepository;
};

export async function requireRepositoryAccess(
  owner: string,
  name: string,
): Promise<RepositoryAccess> {
  const workspace = await loadWorkspace();

  for (const organization of workspace.organizations) {
    const repository = findAccessibleRepository(organization.repositories, owner, name);

    if (repository) {
      return { organization, repository };
    }
  }

  notFound();
}
