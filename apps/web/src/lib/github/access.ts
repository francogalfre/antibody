import type { AccessibleRepository, GitHubRepository } from "@/lib/github/schema";

export function selectAccessibleRepositories(
  installationRepositories: GitHubRepository[],
  userRepositories: GitHubRepository[],
  installationId: number,
): AccessibleRepository[] {
  const readableByUser = new Set(
    userRepositories.filter((repository) => repository.canRead).map((repository) => repository.id),
  );

  return installationRepositories
    .filter((repository) => readableByUser.has(repository.id))
    .map((repository) => ({
      id: repository.id,
      owner: repository.owner,
      name: repository.name,
      defaultBranch: repository.defaultBranch,
      installationId,
    }));
}

export function findAccessibleRepository(
  repositories: AccessibleRepository[],
  owner: string,
  name: string,
): AccessibleRepository | null {
  const lowerOwner = owner.toLowerCase();
  const lowerName = name.toLowerCase();

  return (
    repositories.find(
      (repository) =>
        repository.owner.toLowerCase() === lowerOwner &&
        repository.name.toLowerCase() === lowerName,
    ) ?? null
  );
}
