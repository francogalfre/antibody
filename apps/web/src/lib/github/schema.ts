export type GitHubRepository = {
  id: number;
  owner: string;
  name: string;
  defaultBranch: string;
  canRead: boolean;
};

export type AccessibleRepository = {
  id: number;
  owner: string;
  name: string;
  defaultBranch: string;
  installationId: number;
};

export type UserInstallation = {
  installationId: number;
  accountId: number;
  accountLogin: string;
  accountType: string;
};

export type TokenPermissions = Record<string, "read" | "write">;

export type InstallationCredential = {
  token: string;
  expiresAt: string;
};

export type TokenRequest = {
  installationId: number;
  permissions: TokenPermissions;
  repositoryName?: string;
};
