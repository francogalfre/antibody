import { FormFailureError } from "@/lib/forms/failure";
import { isAccountAdministrator } from "@/lib/github/installations";
import { loadWorkspace } from "@/lib/organization/workspace";

import type { OrganizationAccess, Workspace } from "@/lib/organization/schema";

export class OrganizationAccessError extends FormFailureError {}

function findOrganization(workspace: Workspace, owner: string): OrganizationAccess {
  const lowerOwner = owner.toLowerCase();

  const found = workspace.organizations.find(
    (organization) => organization.installation.accountLogin.toLowerCase() === lowerOwner,
  );

  if (!found) {
    throw new OrganizationAccessError("This account has no Antibody installation you can use.");
  }

  return found;
}

export async function requireAdministeredOrganization(owner: string): Promise<OrganizationAccess> {
  const workspace = await loadWorkspace();
  const organization = findOrganization(workspace, owner);

  const isAdministrator = await isAccountAdministrator(
    workspace.accessToken,
    organization.installation,
    workspace.userLogin,
  );

  if (!isAdministrator) {
    throw new OrganizationAccessError("Only an owner of this account can change this.");
  }

  return organization;
}
