const GITHUB_APPS_URL = "https://github.com/apps";

export function buildInstallUrl(applicationSlug: string): string {
  return `${GITHUB_APPS_URL}/${applicationSlug}/installations/new`;
}
