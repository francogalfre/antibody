export type GitHubRepository = {
  id: number;
  owner: string;
  name: string;
  canRead: boolean;
};

export type AccessibleRepository = {
  id: number;
  owner: string;
  name: string;
  installationId: number;
};

export type UserInstallation = {
  installationId: number;
  accountId: number;
  accountLogin: string;
  accountType: string;
};
