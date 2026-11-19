import { redirect } from "next/navigation";

import { loadWorkspace } from "@/organization/workspace";
import { syncOrganization } from "@/organization/sync";

export const dynamic = "force-dynamic";

const REPOSITORIES_PATH = "/repositories";

export async function GET(): Promise<never> {
  const workspace = await loadWorkspace();

  await Promise.all(
    workspace.organizations.map((access) => syncOrganization(workspace.userId, access)),
  );

  redirect(REPOSITORIES_PATH);
}
