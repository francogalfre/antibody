import { WORKFLOW_PATH } from "@/lib/setup/files";

import type { GitHubClient } from "@/lib/github/client";
import type { RepositoryTarget } from "@/lib/setup/schema";

const NOT_FOUND_STATUS = 404;

export async function readWorkflowText(
  client: GitHubClient,
  target: RepositoryTarget,
): Promise<string | null> {
  try {
    const response = await client.request("GET /repos/{owner}/{repo}/contents/{path}", {
      ...target,
      path: WORKFLOW_PATH,
    });

    if (Array.isArray(response.data) || response.data.type !== "file") {
      return null;
    }

    return Buffer.from(response.data.content, "base64").toString("utf8");
  } catch (error) {
    if (error instanceof Error && "status" in error && error.status === NOT_FOUND_STATUS) {
      return null;
    }

    throw error;
  }
}
