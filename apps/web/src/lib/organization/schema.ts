import type { AccessibleRepository, UserInstallation } from "@/lib/github/schema";

export type OrganizationAccess = {
  organizationId: string;
  installation: UserInstallation;
  repositories: AccessibleRepository[];
};

export type Workspace = {
  userId: string;
  userLogin: string;
  accessToken: string;
  organizations: OrganizationAccess[];
};
