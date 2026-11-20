import type { GitHubClient } from "@/lib/github/client";
import type { RepositoryTarget, SetupFile } from "@/lib/setup/schema";

const COMMIT_MESSAGE = "chore: add the antibody workflow and configuration";
const FILE_MODE = "100644";

function toTreeEntry(file: SetupFile) {
  return { path: file.path, mode: FILE_MODE, type: "blob", content: file.content } as const;
}

export async function createSetupCommit(
  client: GitHubClient,
  target: RepositoryTarget,
  parentSha: string,
  files: SetupFile[],
): Promise<string> {
  const parent = await client.request("GET /repos/{owner}/{repo}/git/commits/{commit_sha}", {
    ...target,
    commit_sha: parentSha,
  });

  const tree = await client.request("POST /repos/{owner}/{repo}/git/trees", {
    ...target,
    base_tree: parent.data.tree.sha,
    tree: files.map(toTreeEntry),
  });

  const commit = await client.request("POST /repos/{owner}/{repo}/git/commits", {
    ...target,
    message: COMMIT_MESSAGE,
    tree: tree.data.sha,
    parents: [parentSha],
  });

  return commit.data.sha;
}
