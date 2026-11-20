import { redirect } from "next/navigation";

import { loadWorkspace } from "@/lib/organization/workspace";
import { syncOrganization } from "@/lib/organization/sync";

export const dynamic = "force-dynamic";

const REPOSITORIES_PATH = "/repositories";

export async function GET(): Promise<never> {
  const workspace = await loadWorkspace();

  await Promise.all(
    workspace.organizations.map((access) => syncOrganization(workspace.userId, access)),
  );

  redirect(REPOSITORIES_PATH);
}
